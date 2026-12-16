# Session 467 — P231, the F7-supersession wave (2026-12-16)

## The environment (the post-recycle restart)

`git pull` brought the session-466 log commit (`56a8458f` on top of
the P230 push `ba414cec`; the code tree unchanged since P230). The
recycle kept every binary AND the processes (PG 17 on :5432 with the
v1.2.72 rung on both DBs, Redis answering PING on :6379, the
:8000/:8001/:3000 trio alive). The baseline, re-verified BEFORE any
change: **pytest 4016/4017 — the single failure was the p173
`test_the_view_threads_the_callers_sid` row, the SAME second-boundary
coin-flip class P230 root-caused for the `_enroll_passkey` family
(the p173 family rides the `_enabled_device` TOTP-arm helper the P230
re-mint sweep never covered; the row passed 6/6 in isolation — LIVE
root-caused this session and folded into the wave as Z4/C3) · vitest
1314/1314 (160 files) · tsc 0 · eslint 0 · e2e:full 86/86 with the
mobile-nav family inside (the TWENTY-FIRST consecutive live proof, NO
TailwindCSS v4 bug) · rls_smoke 17/17 as `ledgersg_app` on :8001 ·
census 42/141 · schema header v1.2.72 · the P230 gates 19/19**.

## The audit (the mandated fresh-eyes pass over the P230 changes)

Two read-only Explore legs (AUDIT-1: the security seam — the 101-site
repoint completeness, the refresh gate, the atomic tails, the iat
guard, the gate module, the harness fix; AUDIT-2: the
Docker/docs/corpus claims vs the tree) + the operator's own source
verification + the live baseline's own find. The three independent
audit reports re-validated: every finding is FIXED by P227-P230,
REGISTERED, or in the IGNORED dev/demo family (the owner's standing
instruction). The findings (the full table in the P231 plan):

- **Z1 (the register's head item — LSG9-M03, CONFIRMED at source):**
  the F7 amendment-request lifecycle had NO successive supersession
  (the table-level UNIQUE blocked every second F7; the idempotence
  returned the terminal FILED UUID), NO source lineage (a notes
  string; the proposal sourced the OLDEST F5), NO filing-time expiry
  (an expired request filed forever), and NO supersession stamping
  (the corrected record kept its FILED status).
- **Z2/Z3 (AUDIT-1):** the refresh rotation's row-read→mint TOCTOU
  (a stamp landing in the gate-block span resurrected a lineage); the
  tenant middleware's cutoff-free decode (the one in-process seam a
  revoked token was still honoured on).
- **Z4 (LIVE — the baseline run's own failure):** the flake-closure
  family extends beyond `_enroll_passkey` — the `_enabled_device`
  TOTP-arm family (p173/p174/p179) and the p139 register journey rode
  the same coin flip.
- **Z5-Z9 (AUDIT-2):** the label-truth set — the poster's prov line
  said "sprint P229" under P230 figures while the p213 gate captured
  the sprint number without asserting it (the unpinned-capture
  class); the sandbox SKILL intro carried 3998; DEPLOYMENT's
  Docker-route pair said 35/117 (seven generations stale); two
  misleading era labels (the orchestrator's reset path + the docker/
  runner's header); the p104 docstring + the p110 method name.
- **Z10/Z11:** the register re-validated at source (the F8 public
  route still absent — `urls.py` carries only declare-final/retained-
  assets; the payment one-shot confirmed) — every statutory item
  stays REGISTERED, each its own rung+ADR wave.

## The fix (TDD-first — 19 gate rows: 16 RED first, then GREEN; schema rung v1.2.73)

- **The gates RED on the unfixed tree:**
  `tests/gst/test_f7_supersession_p231.py` (a1-a3 the
  successive-supersession family + the constraint split, b1-b4 the
  14-day expiry + the auditor extension, c1-c2 the supersession
  stamping + the legacy tolerance, d1 the stale-source refusal, e1-e2
  the proposal lineage + the legacy fallback, f1-f2 the schema-source
  pins + the serializer exposure) + `tests/security/
  test_seam_hardening_p231.py` (g1-g1b the mint-time re-read, g2-g3
  the middleware cutoff pin + the control). 16 RED + 3 controls
  (b2, c2, g3) — measured on the P230 tree.
- **The v1.2.73 rung** (`scripts/apply_p231_rung.py`, the
  apply_p229 precedent — applied + verified on BOTH live DBs: "3
  columns, 2 partial uniques, 0 old constraint"): gst."return" gains
  `source_return_id` (+ the guarded FK) + `requested_at` +
  `revision_no`; the table-level UNIQUE is DROPPED and replaced by
  `uq_gst_return_f5_f8_period` (the old F5/F8 semantics exactly) +
  `uq_gst_return_f7_active` (ONE ACTIVE F7 per period, unlimited
  historical). The census HOLDS 42/141 (columns and indexes move
  neither count); the P201 overlap trigger needs no change (non-F5
  rows pass through by design).
- **The service seam:** `request_f7` validates the source is the
  period's LATEST filed record (the typed `stale_f7_source` refusal —
  the COALESCE(filed_at, created_at) resolution), returns the
  existing F7 only while ACTIVE, mints the SUCCESSOR after a terminal
  F7 (revision_no stamped under the source row lock), and stamps the
  lineage triple; `file_return` refuses an expired request (the typed
  `f7_request_expired` — day 14 files, day 15 refuses; F5/F8 due
  dates are not request expiries) and marks the superseded source
  AMENDED in the same transaction (the §11e-sanctioned FILED→AMENDED
  write: the status, the notes line, the declaration amendments
  append); `extend_f7_deadline` (service + the
  `returns/<id>/extend-f7-deadline/` route, CanFileGST) records the
  IRAS officer's deadline with the evidence trail; the proposal + the
  confirm trail source the F7's OWN lineage link first (the F8→F7
  lineage) with the latest-filed-any-type fallback; the detail
  serializer exposes the lineage triple read-only. The design record:
  `docs/ADR-P231-F7-supersession.md`.
- **The seam hardening:** the refresh rotation re-reads the cutoff
  immediately before the successor mint (the `_mint_time_cutoff`
  helper + the extracted `_pre_cutoff` predicate — the gate block's
  own logic, one source of truth; the window shrinks to the mint
  span; the full linearisation is REGISTERED with the deadlock
  analysis sketch); the tenant middleware consults the cutoff on the
  row it already loads (a pre-cutoff token is ANONYMOUS in-process —
  no request.user, no RLS GUC; the DRF layer owns the typed 401s).
- **The flake closure (C3):** the at-risk classification walked every
  `_enabled_device` file (13) and every `_register_passkey` file (6):
  the at-risk sites are exactly the five where a pre-arm client token
  is ridden post-arm (p173 ×2, p174 ×1, p179 ×1 — the ARM-FIRST
  REORDER; p139 ×1 — the helper re-mint, the P230 doctrine). The
  safe sites (the post-arm mints, the AllowAny surfaces, the
  force_authenticate calls, the service seams) are untouched. Six
  consecutive stress runs of the closed families: clean.
- **The label truth (D1-D9):** the poster's prov line → sprint P231
  + the p213 gate GAINS the sprint-number assertion (the unpinned
  capture closes); the sandbox SKILL intro → 4036; DEPLOYMENT's
  Docker-route pair → 42/141; the orchestrator's reset path → "the
  P230 compose"; the docker/ runner's header → the P231 matrix; the
  p104 docstring re-aim + the p110 method rename; the corpus bump
  (`scripts/bump_status_corpus_p231.py` — the manifest + the six
  surfaces + the poster + TESTING.md + the runner expect-lines + the
  Hostinger skill + the z-sandbox SKILL/summary/env addenda);
  CHANGELOG 3.99.64 + the API guide 3.99.36 (the F7 contract + the
  extension route).

## The fallout discovery run (10 failures → all closed)

The full suite over the remediated tree: 4026 passed + 10 expected
mid-flight failures — (a) the p201 overlap-exemption fixture carried
a frozen 2026-02-28 F7 due date (now an EXPIRED request under the new
gate — the fixture re-aimed to a current window, the test's own
overlap-exemption intent unchanged); (b) six doc-truth surfaces the
bump's plain sweeps missed (the README/CLAUDE Database rows' bare
v1.2.72, the backend README's schema line, DEPLOYMENT §13's ladder —
the new v1.2.72→v1.2.73 row added, the poster's meta description +
stat-note comma forms); (c) the two lint rows (the gate modules' ten
ruff findings — the TC001/C408/F841×2/SIM117×3/E501×3 set, all
fixed); (d) the p207 sweep-note window (the 3.99.36 entry pushed the
P216-era notes past 16000 — widened to 20000, the in-step
convention). The production mypy pass on the changed files surfaced
one redundant cast (closed in-step).

## The final matrix (the wave's Definition of Done)

pytest **4036/4036** (4017 + 19) · vitest **1314/1314** · tsc 0 ·
eslint 0 · ruff 0 · mypy 0 on the changed files · the stress families
six-run clean · e2e:full **86/86** on the remediated tree (the
restarted :8000/:8001 pair) · mobile-nav 17/17 live (the TWENTY-SECOND
consecutive proof, NO TailwindCSS v4 bug) · rls_smoke 17/17 · census
**HOLDS 42/141** on both DBs · schema **v1.2.73** (the rung applied +
verified; the version-gate sweep re-aimed 41 assertion literals
across 36 files via `scripts/reaim_version_gates_p231.py`) · the
corpus pins green (the manifest 4036/1314/86/5436) · the env parity
holds (the wave reads ZERO new env vars) · the screenshots
**2774-2783** (the P230 surface set mirrored) · badge **5417 →
5436**.

## The standing register after this wave

The three remaining statutory redesigns (the F8 public creation
route — the P232 candidate; the payment reconciliation; the UEN
claim-verification) + the filing-governance defaults + the GitHub
branch-protection owner action + the UX/scope notes + the per-session
`revoke_session` TTL rider + the tests-tree mypy pin (3441 pinned vs
~3541 actual) + the daemon-equipped Docker `up && onboard` run + the
e2e cascade exposure (Y17) + the P194 breach-flag TTL residual (Y18)
+ the refresh straddle same-second residual + the mint-span residual
(the full linearisation's deadlock analysis sketch) stay REGISTERED.
The dev/demo posture family stays IGNORED per the owner's standing
instruction.
