# Session 469 — P232, the F8-creation-route wave (2026-12-16)

## The environment (the post-recycle survival)

`git pull` brought the session-468 log commit (`07a3250c` on top of
the P231 push `f8fb0cd6`; the code tree unchanged since P231). The
recycle kept every binary AND the processes (PG 17.12 rootless with
the v1.2.73 rung on both live DBs — the F7 partial uniques verified
present; Redis answering PING; the :8000/:8001/:3000 trio alive and
healthy). The baseline, re-verified BEFORE any change: **pytest
4036/4036 (8:09 — zero failures, no live flake in the baseline
draw) · vitest 1314/1314 (160 files) · tsc 0 · eslint 0** · census
42/141 policies on both DBs · schema header v1.2.73.

## The audit (the mandated fresh-eyes pass over the P231 changes)

Two read-only Explore legs (AUDIT-1: the F7 statutory seam at source
with runtime probes against the live test DB; AUDIT-2: the corpus
truth across all 15 status surfaces + the F8-route scoping) + the
operator's own source verification of every finding. The three
independent audit reports re-validated: every finding is FIXED by
P227-P231, REGISTERED, or in the IGNORED dev/demo family (the
owner's standing instruction). The corpus truth held everywhere
(zero stale counts — only attribution/version-cell lag). The
findings (the full table in the P232 plan):

- **Z1 (the wave's HIGH — runtime-confirmed by AUDIT-1):** the
  documented amend-then-F7 lifecycle 500s post-P231 — `request_f7`
  accepts an AMENDED source (the P158 doctrine), but the P231
  supersession stamp writes the AMENDED row and the §11e
  immutability trigger sanctions ONLY the FILED→AMENDED transition:
  the AMENDED→AMENDED evidence append matched no clause and the
  WHOLE filing transaction died as an unhandled ProgrammingError.
  The ADR-P231 assumption ("the source is FILED at stamp time")
  never covered the amend-first flow.
- **Z2/Z3/Z4 (LSG9-M04 — the register's head statutory item,
  CONFIRMED at source):** `create_f8_final` was externally
  unreachable (31 call sites, all tests — no route invokes it); the
  retained-asset declaration was OPTIONAL at filing
  (`never_blocks_filing`); and the schedule could mutate UNDER a
  standing declaration (the staleness hole, found this session's
  own source walk).
- **Z5/Z6/Z7/Z8/Z9 (the P231 residuals):** the expired-F7 "fresh
  request" remedy was undeliverable (the idempotence returned the
  same dead DRAFT — runtime-probed); `extend_f7_deadline` accepted
  PAST deadlines (runtime-probed); the middleware's cutoff pin
  missed the session-authenticated early-return path; the
  serializer's "read-only" lineage triple was 2/3 writable (live
  introspection); fresh installs landed a duplicate FK on
  `source_return_id` (scratch-DB-confirmed).
- **Z10/Z11:** the stamp's `previous_status` hardcode; the
  label-truth residue (the README's +19 attribution one wave behind
  under the 4036 count, the version-cell drift v0.9.3/v0.9.6 vs the
  pyproject's 1.0.0, the extend-route's missing HTTP-level rows).

## The fix (TDD-first — 24 gate rows + the p228 invariant: 20 RED first, then GREEN; schema rung v1.2.74)

- **The gates RED on the unfixed tree:**
  `tests/gst/test_f8_creation_route_p232.py` (a1-a7 the public
  route family, b1-b4 the completeness gate + the staleness closure
  + the remedy, b5×3 the schema-source pins) +
  `tests/gst/test_f7_repairs_p232.py` (c1 the AMENDED-source filing
  — the HIGH regression's own row, c2 the FILED-source control, c3/c4
  the expired-request retirement + the tombstone's unfileability,
  c5 the extension validation, c6 the serializer triple, d1/d1b the
  middleware session-path pin + the control, d2 the extend-route
  HTTP wiring, d3 the model pin). 20 RED + 4 controls (b2, b4, c2,
  d1b) measured on the P231 tree.
- **The v1.2.74 rung** (`scripts/apply_p232_rung.py`, the
  apply_p231 precedent — applied + verified on BOTH live DBs: "the
  evidence-append clause, the widened CHECK, the sole named FK"):
  the immutability trigger's THIRD sanctioned write — the
  APPEND-ONLY AMENDED-row evidence clause (the notes can only GROW:
  `NEW.notes LIKE (COALESCE(OLD.notes,'') || '%')`; the declaration
  can only GAIN: JSONB containment `OLD <@ NEW`; a NULL pair stays
  NULL); the status CHECK widens with `'EXPIRED'` (the F7 request
  tombstone); the CREATE TABLE's inline REFERENCES on
  `source_return_id` is GONE (the named DO-block FK is the sole
  constraint — the fresh-install FK dedup, re-proven on a scratch
  DB: FRESH LOAD OK, one named FK, the widened CHECK).
- **The F8 public route (the statutory core):**
  `POST /api/v1/{org_id}/gst/returns/create-f8/` — the F8 family's
  own permission posture (CanFileGST), an empty body (the segment
  derives from the org's filing record), the `gst_registration`
  step-up scope (the deregistration journey's ONE ceremony — the
  org toggle and the final return's creation share the window; the
  P218 scope-stamping doctrine), idempotent over the period. The
  service threading is the declare-final precedent's own
  (actor_id=None default; the ROUTE always threads).
- **The filing-completeness gate + the staleness closure:**
  `file_return` refuses an undeclared F8 with the typed
  `retained_assets_undeclared` (the audit's acceptance line:
  "unresolved declarations cannot file"); `add`/`remove_
  retained_asset` VOID any standing declaration when the schedule
  mutates (the certification dies with the evidence it certified —
  the re-declare is the two-call remedy).
- **The F7 repairs:** the stamp captures the HONEST
  `previous_status` (the AMENDED-source case records "AMENDED");
  the expired-request retirement (the re-request retires the dead
  DRAFT to EXPIRED — the tombstone, the revision history preserved
  — and mints the successor with a fresh 14-day window; the
  `f7_request_expired` remedy is finally TRUE); the extension
  past-date refusal (the typed `invalid_deadline`); the
  middleware's session-path pin (a post-EPOCH revocation stamp →
  ANONYMOUS, fail-closed); the serializer's read-only triple.
- **The flake-closure extension (the live baseline's own find this
  session):** the fallout run surfaced the p142 passwordless family
  riding the SAME second-boundary coin flip (the
  `_register_passkey` helper + the SHARED api_client/auth_client
  fixture instance — the dead pre-arm token carried into the
  passwordless BEGIN; live-reproduced 3/6 on the CLEAN P231 tree —
  a pre-existing latent flake, not P232 fallout). The P230/P231
  re-mint doctrine applied to the helper: 8/8 stress clean.

## The fallout discovery run (17 failures → all closed)

The full suite over the remediated tree: 4043 passed + 17 expected
mid-flight failures — (a) the p158 raw-scan lesson (a NEW class
this session: an apostrophe in a schema COMMENT line breaks the
RS-AT gate's raw-text quote-pairing for everything after it —
schema comments stay apostrophe-free now); (b) the p119 doctrine
collision (the broad AMENDED→AMENDED clause let a raw
`SET notes='TAMPERED'` through — closed by the append-only DB-level
semantics: the prefix-LIKE + the JSONB containment); (c) the
corpus-bump family (the p84/p91/p213/p214/p216/p225/p228 rows —
the bump script + the comma-form/cell-form stragglers); (d) the
p228 multi-definition enumeration (the trigger's rung
re-application enumerated + the code-identity invariant row — the
+1 row that moved the count to 4061); (e) the p207 sweep-note
window (20356 — widened 20000 → 24000, the in-step convention);
(f) the p142 flake (the doctrine fix above).

## The final matrix (the wave's Definition of Done)

pytest **4061/4061** (4036 + 24 gates + 1 invariant) · vitest
**1314/1314** · tsc 0 · eslint 0 · ruff 0 · mypy 0 on the changed
files · e2e:full **86/86** on the remediated tree · mobile-nav
17/17 live (the TWENTY-THIRD consecutive proof, NO TailwindCSS v4
bug) · rls_smoke 17/17 · census **HOLDS 42/141** on both DBs ·
schema **v1.2.74** (the rung applied + verified; the version-gate
sweep re-aimed 41 assertion literals across 36 files via
`scripts/reaim_version_gates_p232.py`) · the corpus pins green
(the manifest 4061/1314/86/5461 via
`scripts/bump_status_corpus_p232.py`) · the env parity holds (the
wave reads ZERO new env vars) · the screenshots **2784-2793** (the
P231 surface set mirrored, the mobile-nav pair's dimming signature
verified) · badge 5436 → **5461**.

## The standing register after this wave

The M04 deeper pieces (the retained-asset exact-box compute into
Boxes 1/6, the cross-cancellation supplies, the
outstanding-payments gate) + M05 (the payment reconciliation) + M06
(the UEN claim-verification) + M07 (the filing-governance defaults)
+ the GitHub branch-protection owner action + the UX/scope notes +
the per-session `revoke_session` TTL rider + the tests-tree mypy
pin + the daemon-equipped Docker `up && onboard` run + Y17 + Y18 +
the refresh straddle same-second residual + the mint-span residual
stay REGISTERED — each its own rung+ADR wave. The dev/demo posture
family stays IGNORED per the owner's standing instruction.
