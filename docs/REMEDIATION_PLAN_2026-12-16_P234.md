# REMEDIATION PLAN — P234 — 2026-12-16 (session 473)

## The remedy-truth and env-parity wave (the session's own fresh-eyes audit over the P233 changes: the EXPIRED tombstone's dead-end remedy copy at two seams + the race catch's narrowing + the route/rung pin gaps + the env-example parity family)

The head: `f672b54c` (the session-472 log commit on top of the
P233 push `2b621f62`; the code tree unchanged since P233). The
environment survived the recycle whole (PG 17.12 rootless with the
v1.2.75 rung on both live DBs — the literal-prefix clause verified
present by this session's own probes; Redis answering PING; the
:8000/:8001/:3000 trio alive and healthy). The baseline, re-verified
BEFORE any change: **pytest 4081/4081 (8:25, zero failures — no live
flake this session) · vitest 1314/1314 (160 files) · tsc 0 ·
eslint 0** · census 42/141 policies on both DBs · schema header
v1.2.75 · the P233 gates inside the 4081.

## This session's own audit (the mandated fresh-eyes pass over the P233 changes)

Two read-only Explore legs (AUDIT-1: the P233 statutory seam at
source — the EXPIRED terminality gate's copy fidelity, the race
catch, the declaration lock, the v1.2.75 rung's three bodies, the
gate modules' design, the substrate-recovery trio, with live DB
probes; AUDIT-2: the corpus truth across ~30 status surfaces + the
root/backend/web env-example parity + the frontend mobile-nav/
Tailwind v4 posture + the vitest/playwright configs + the three
independent audit reports re-validated finding-by-finding) + the
operator's own source verification of every finding below. The
three independent audit reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-16_{1,2,3}.md`)
re-validated against the tree: **all 55 findings carry a recorded
disposition** (FIXED by P226-P233, REGISTERED, IGNORED per the
owner's standing dev/demo instruction, or NO-ACTION by recorded
triage) — zero orphans, matching the P228 W8 closure claim. The
mobile-nav verdict: CLEAN at source (the component, the three-tier
defense, the Tailwind v4 posture 4.2.1 CSS-first — the one benign
shadcn `dark:` scaffold residue in `alert.tsx` unchanged, the
documented posture). The vitest (4.1.12 + the coverage ratchet) and
playwright (1.58.2, serial live runs) configs verified current —
the "add the suites" demand is the standing state, re-proven by
this session's matrix. The findings — the validated material:

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---------|----------|------------------------|-----------|
| Y1 | **`generate_f5`'s EXPIRED refusal copy is a semi-dead-end (the plan-vs-code fidelity gap).** The widened gate reuses the FILED/AMENDED message verbatim ("the filed return is the statutory record and is immutable. Use the amendment flow to correct it"). For an EXPIRED tombstone: (a) it was never *filed*; (b) `request_f7` on the EXPIRED row itself refuses (the source must be FILED/AMENDED, `return_service.py:2341`), so "the amendment flow" pointed at the tombstone is a dead end. The P233 plan's B1 promised the message would "name the remedy honestly (the successor F7 is the live request; a fresh request is the operator's path after a retirement)" — the code comment above the gate documents exactly that, but the MESSAGE the operator receives does not carry it. The P233 e-family pins only "EXPIRED" + "immutable" | Low (copy truth — the statutory remedy chain the Z1 finding's own class condemned, on the compute seam) | CONFIRMED at source by AUDIT-1 + this session's read of the gate, the `request_f7` source check, and the P233 plan's B1 row | B1 + the r-rows |
| Y2 | **`file_return` now advertises a dead remedy for EXPIRED rows (the Z1 residue, on the file seam).** An EXPIRED row falls past the FILED/AMENDED branch to the generic status branch: "compute the return first (POST … the generation seam)" — but `generate_f5` now refuses EXPIRED (P233/B1). Pre-P233 the advertised chain compute→file walked (the resurrection); post-P233 the advertised path dead-ends at the immutable refusal. The honest `f7_request_expired` copy (the successor remedy) is unreachable for a past-due EXPIRED F7 because the status gate at :1629 fires before the F7-expiry gate at :1668 | Low (copy truth; the operator is still refused — no integrity break) | CONFIRMED at source by AUDIT-1 + this session's read of the gate order | B2 + the r-rows |
| Y3 | **The create-f8 race catch is not narrowed to the unique constraint — inconsistent with the P219 house doctrine 60 lines away.** `create_f8_final` uses a bare `except IntegrityError` → re-read → return winner (`return_service.py:3091-3099`), while `add_retained_asset` narrows its catch by SQLSTATE + constraint name (`_integrity_error_is_retained_asset_duplicate`, :561) precisely so "every other integrity failure re-raises through the honest typed refusal … never the raw 500". A non-unique IntegrityError on the insert (a future CHECK/NOT-NULL/FK violation) coinciding with a concurrently-committed F8 with `period_end == dereg` would answer a wrong 201 "race won", masking a genuine failure. Practical risk today negligible (the Z2 gate guards `chk_return_dates` before the insert; the re-read key equals the idempotence key) — a hardening/narrowing gap, not a live bug | Low | CONFIRMED at source by AUDIT-1 (Reasoned) + this session's read of both catch shapes | B3 + the n-rows |
| Y4 | **The `f8_degenerate_segment` refusal is unpinned at the ROUTE level.** The P233 plan's f1/f2 promised "POST `create-f8/` → the typed 400" but the landed tests call `GSTReturnService.create_f8_final` directly (`test_f8_segment_repairs_p233.py:103,116`). The route is thin and code-surfacing is proven for other codes (the P232 a5 `outstanding_returns_unfiled` row), but a route regression (an envelope change dropping THIS code) would not be caught by the P233 rows | Low (test-coverage gap) | CONFIRMED at source by AUDIT-1 + this session's read of the test bodies | the n-rows (the route pins) |
| Y5 | **Two pin-coverage gaps in the P233 gate family.** (a) f5 "the lock pin" asserts the source STRING `select_for_update` (the p18 doctrine — RED-first proven, but no behavioral TOCTOU row exists); (b) f7b's docstring claims "all three trigger bodies" but only `database_schema.sql` is checked — `scripts/apply_p233_rung.py`'s body is pinned by no test (AUDIT-1 mechanically diffed it against §11e: code-identical 50/50 — a drift-guard gap, not a drift) | Info | CONFIRMED at source by AUDIT-1 | the n-rows (the rung-script body pin) |
| Y6 | **`_get_f8_for_declaration`'s immutable window omits EXPIRED** (refuses only `("FILED","AMENDED")`, `return_service.py:3138`). An EXPIRED F8 would pass the schedule/declaration window. Theoretical only: no seam mints EXPIRED F8s (the P232 retirement is F7-only) — but the P233 widened every sibling gate, and the file is touched this wave anyway | Info (defense-in-depth) | CONFIRMED at source by AUDIT-1 (Reasoned) | B4 + the n-rows |
| Y7 | **A pre-existing stale comment in the compactor** (not P233 fallout): `compact_demo_substrate.py:308-312` still says the bootstrap "does NOT mint (phone, address_line_1, postal_code …)" while the P129 restore immediately below carries `address_line_1: "1 Raffles Place"` — the sentence contradicts the code under it | Info (docs truth) | CONFIRMED at source by AUDIT-1 | C6 |
| Y8 | **DEPLOYMENT §9's `test:e2e:full` row is stale** (`docs/DEPLOYMENT.md:1721-1722`): "74 specs: 15 always + 59 backend-gated" / "(74/74 live-green…)" vs the manifest's **86 specs: 15 always + 71 backend-gated**. The P233 re-aim fixed the §9 vitest row (pinned by g3) but this e2e row in the same block escaped — the exact unpinned-surface drift class the p233 gate was built to kill, one row short | Low (docs truth — the LSG9-L03/LSG10-L06 recurrence) | CONFIRMED at source by AUDIT-2 + this session's read | C1 + the p-rows |
| Y9 | **The z-sandbox SKILL's §0.1 target sentence is internally contradictory** (`docker/z-sandbox-tests-execution_SKILL.md:42-44`): "the **P232** upstream brief … moves the target to **4081 / 1314 / 86** at **v1.2.74**" — but 4081/v1.2.75 is the P233 brief; P232 was 4061 at v1.2.74 (the refresh summary's own P232 row says so). Root cause: the P233 bump's PLAIN_SWEEPS replaced 4061→4081 but the schema-version pair matched the prefixed form only, and no sweep retargeted the "P232" label | Low (docs truth) | CONFIRMED at source by AUDIT-2 + this session's read | C2 + the p-rows |
| Y10 | **`apps/web/.env.example`'s e2e header carries a P13/P99-era figure**: "These gate the backend-dependent e2e specs (**48 of the 63** in the suite)" vs the manifest's **71 of the 86** — a living doc row, unpinned | Low (docs truth) | CONFIRMED at source by AUDIT-2 + this session's read | C3 + the p-rows |
| Y11 | **The root `.env.example` index map is missing NINE settings-read backend vars**: `WEBAUTHN_ORIGIN`, `WEBAUTHN_RP_ID`, `MFA_ENCRYPTION_KEY`, `MFA_ENCRYPTION_KEY_PREVIOUS`, `BREACH_PASSWORD_CORPUS_FILE`, `BREACH_EMAIL_CORPUS_FILE`, `BREACH_CORPUS_MAX_BYTES`, `HEALTH_DETAIL_TOKEN`, `TRUSTED_PROXIES` — all present in `apps/backend/.env.example` (the P134-P193 waves landed them), all read by `config/settings/*.py`, all absent from the root index whose own header claims "every live variable, verified against the code". The index's re-verification log tail stops at P211; `scripts/env_example_sweep.py` checks only the two app templates, so the root map drifts silently. **This is the owner's standing `.env.example`-matches-the-codebase deliverable** | Low (env parity — the task's explicit deliverable) | CONFIRMED at source by AUDIT-2 + this session's var-by-var grep of root template vs `apps/backend/.env.example` vs the settings readers | C4 + the p-rows |
| Y12 | **The `WEBAUTHN_RATELIMIT_IP/USER` template rows are inert**: `apps/backend/.env.example:191-192` documents the pair, but `base.py:450-451` and `development.py:166-167` HARDCODE the settings values — setting them in `.env` does nothing (the rows imply an operability they do not have). The fix follows the P215/CR pattern: wire via `config()` with today's literals as the defaults (default-parity, env honoured — the canonical/CI/docker behaviour unchanged by construction) | Low (env truth) | CONFIRMED at source by AUDIT-2 + this session's read of both settings files | B5 + the s-rows |
| Y13 | **`apps/web/.env.example`'s e2e section is missing THREE vars the tooling actually reads**: `E2E_BACKEND_LOG` (`scripts/e2e-full-runner.mjs:66`, `e2e/forced-reset.spec.ts:55`), `E2E_FORCED_RESET_EMAIL`/`E2E_FORCED_RESET_PASSWORD` (`e2e/creds.ts:57`, the runner's :216) — P141/P199-era additions, never added to the template | Low (env parity) | CONFIRMED at source by AUDIT-2 + this session's read of the three reader sites | C5 + the p-rows |
| Y14 | **The register re-validated at source this session:** M04's deeper pieces (the retained-asset exact-box compute into Boxes 1/6, the cross-cancellation supplies), M05 (the payment reconciliation), M06 (the UEN claim-verification), M07 (the filing-governance defaults) + the standing rows (the branch-protection owner action, the UX/scope notes, the revoke_session rider, the daemon-equipped Docker run, Y17, Y18, the refresh straddle + mint-span residuals). The dev/demo posture family stays IGNORED per the owner's standing instruction | REGISTERED | Re-validated | stays REGISTERED |

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Leg B, then C)

**NO schema rung this wave** (v1.2.75 holds; the census HOLDS at
42/141 — no tables, no policies, no trigger bodies move). The wave
is service-copy + catch-narrowing + pins + docs/env parity.

### Leg A — the gate modules (RED first)

`tests/gst/test_remedy_copy_p234.py` (the Y1/Y2 family — the
`_expired_f7` fixture mirrors the P233 e-family's own shape):

- **r1 (the compute-seam remedy copy):** an EXPIRED F7 (retired via
  the P232 flow) → `generate_f5` with force → the typed refusal
  `return_expired_immutable` whose copy names the honest remedy (the
  successor F7 / the fresh request on the FILED source) and NEVER
  "the amendment flow" (the dead end on the tombstone row). RED (the
  copy today is the FILED/AMENDED message).
- **r2 (the file-seam remedy copy):** the same EXPIRED row →
  `file_return` → the typed refusal `return_expired_unfileable`
  whose copy names the successor/fresh-request remedy and NEVER
  "compute the return first" (the dead path post-P233). RED (the
  generic branch's copy fires today).
- **r3 (the FILED control at the compute seam):** a FILED F5 →
  `generate_f5` → the EXISTING amendment-flow copy, code
  `validation_error` (the unchanged contract — the amendment flow IS
  the honest remedy there). GREEN today and after.
- **r4 (the FILED control at the file seam):** a FILED F5 →
  `file_return` → the existing `return_already_filed` copy (the F7
  request remedy — unchanged). GREEN today and after.

`tests/gst/test_f8_race_narrowing_p234.py` (the Y3/Y4/Y5/Y6
family):

- **n1 (the non-unique violation re-raises):** the insert
  monkeypatched to raise an IntegrityError carrying a CHECK-class
  SQLSTATE (23514) while a winner row EXISTS → the service
  RE-RAISES (never the wrong 201 "race won"). RED (the bare catch
  returns the winner today).
- **n2 (the unique violation still returns the winner):** the same
  monkeypatch shape carrying the unique-violation pair (23505 +
  `uq_gst_return_f5_f8_period`) → the winner's row (the P233 f4
  contract preserved under the narrowed catch). GREEN today and
  after.
- **n3/n4 (the route-level envelope pins):** POST
  `returns/create-f8/` with the two degenerate shapes (the same-day
  registration; the one-day remainder) → 400 +
  `error.code == "f8_degenerate_segment"` (the P232 a5 envelope
  pattern). GREEN today (the pins close the Y4 gap; a route
  regression now fails the suite).
- **n5 (the rung-script body pin):** `scripts/apply_p233_rung.py`'s
  trigger body is code-identical to `database_schema.sql` §11e (the
  Y5b drift-guard — the mechanical diff AUDIT-1 ran by hand becomes
  a standing row). GREEN today.
- **n6 (the declaration window's EXPIRED widen):** an F8 row whose
  status is set EXPIRED directly (the no-production-seam state —
  ORM-minted like every immutable-window gate row) →
  `add_retained_asset` → the typed `return_filed_immutable`
  refusal (the schedule never mutates on a tombstone). RED (the
  window omits EXPIRED today — the mutation would pass).

`tests/security/test_corpus_pins_p234.py` (the Y8-Y13 docs family —
the drift class dies on the surfaces the p233 gate missed):

- **p1 (DEPLOYMENT §9's e2e row):** the `test:e2e:full` row carries
  "86 specs: 15 always + 71 backend-gated". RED (74/15+59 today).
- **p2 (the z-sandbox SKILL target sentence):** the "moves the
  target to **4081 / 1314 / 86**" sentence carries the P233 brief +
  v1.2.75. RED (P232/v1.2.74 today).
- **p3 (the web template's e2e header):** "71 of the 86". RED ("48
  of the 63" today).
- **p4 (the root index's env parity):** the root `.env.example`'s
  backend map carries the nine Y11 vars. RED today.
- **p5 (the web template's e2e var docs):** the template documents
  `E2E_BACKEND_LOG`, `E2E_FORCED_RESET_EMAIL`,
  `E2E_FORCED_RESET_PASSWORD`. RED today.

`tests/security/test_env_seams_p234.py` (the Y12 family — the
p215/CR pattern, subprocess-isolated):

- **s1/s2 (the default-parity pair):** env unset →
  `WEBAUTHN_RATELIMIT_IP/USER` resolve to today's byte-identical
  literals (base "10/minute"/"5/minute"; dev "60/minute" both) —
  the canonical/CI/docker behaviour unchanged by construction.
  GREEN today and after (by construction).
- **s3 (the honour proof):** a scrubbed-env subprocess with
  `WEBAUTHN_RATELIMIT_IP=7/minute` set → the settings value IS
  "7/minute" (the seam honours the operator's env). RED today (the
  settings hardcode; the env does nothing).

### Leg B — the implementation

- **B1 (Y1):** `generate_f5`'s gate branches EXPIRED to its own
  refusal (code `return_expired_immutable`) — the copy names the
  successor F7 as the period's live request and the fresh-request
  path on the FILED source (never the tombstone); the FILED/AMENDED
  message unchanged.
- **B2 (Y2):** `file_return`'s status gate branches EXPIRED to its
  own refusal (code `return_expired_unfileable`) beside the
  FILED/AMENDED branch — the tombstone never files; the copy names
  the successor/fresh-request remedy (never "compute the return
  first").
- **B3 (Y3):** the race catch narrows — a module-level
  `_integrity_error_is_f8_period_race` helper (SQLSTATE 23505 +
  constraint `uq_gst_return_f5_f8_period`, the empty-name pair the
  P219 helper admits) — only the race class returns the winner;
  every other violation re-raises (the honest typed refusal, the
  P219 doctrine).
- **B4 (Y6):** `_get_f8_for_declaration`'s immutable window widens
  to `("FILED", "AMENDED", "EXPIRED")`.
- **B5 (Y12):** the `WEBAUTHN_RATELIMIT_IP/USER` env seams wired
  via `config()` in `base.py` (defaults "10/minute"/"5/minute") and
  `development.py` (defaults "60/minute"/"60/minute") — the P215/CR
  default-parity shape.

### Leg C — the corpus re-aim + the docs (after the gates go GREEN)

- **C1 (Y8):** DEPLOYMENT §9's `test:e2e:full` row re-aimed
  (74 specs: 15+59 → 86 specs: 15+71; the 74/74 parenthetical →
  86/86).
- **C2 (Y9):** the z-sandbox SKILL §0.1 sentence re-aimed (the P233
  brief at v1.2.75; the P232 label retired).
- **C3 (Y10):** `apps/web/.env.example`'s e2e header ("71 of the
  86").
- **C4 (Y11):** the root `.env.example` index map gains the nine
  backend var rows (mirroring `apps/backend/.env.example`'s own
  descriptions, the index's map format) + the re-verification log
  tail note.
- **C5 (Y13):** `apps/web/.env.example`'s e2e section documents the
  three tooling vars (the runner's own default shapes).
- **C6 (Y7):** the compactor's stale pre-P129 sentence corrected.
- **C7:** `CHANGELOG.md` 3.99.67 entry; the API guide's two new
  typed codes (`return_expired_immutable`,
  `return_expired_unfileable`) + its version bump; the poster's
  stat tile if the badge count moves; DEPLOYMENT §13 (the P234
  rungless note — v1.2.75 holds); the setup-SKILL's session note;
  `worklog.md`; `docs/session_473.md`.
- **C8 (the deliverables):** the session-473 screenshot set (the
  canonical 10-page captures + the mobile-nav pair); the
  `.env.example` parity proven by the p4/p5 rows (the owner's
  standing deliverable); the backend Docker set re-verified (the
  four files compile + the health script's self-test; NO rung this
  wave so the v1.2.75 probe stays current); the docker/ mirror
  surfaces re-verified (only C2's sentence moves); README/AGENTS/
  CLAUDE's alternative-deployment pointers re-verified; the corpus
  bump script `scripts/bump_status_corpus_p234.py` (the P233
  precedent) with the final counts.

## The execution order

1. Leg A gates written → RED verified on the unfixed tree (the
   counts recorded).
2. Leg B implementation → the gates GREEN.
3. The fallout run (the full pytest) → classification → the corpus
   bump (C1-C5) → the final matrix: pytest x2, vitest, tsc,
   eslint, ruff, mypy, rls_smoke, e2e:full (the 25th consecutive
   mobile-nav proof), the p234 corpus gate.
4. Leg C docs + the deliverables → the worklog + the session log.
5. The commit + the push (the SSH wrapper, main only).

## The registered remainder (unchanged)

M04's deeper pieces (exact-box compute, cross-cancellation
supplies), M05 (payment reconciliation), M06 (UEN verification),
M07 (governance defaults) — each its own rung+ADR wave. The
dev/demo posture family stays IGNORED (the owner's standing
instruction).

## The execution record (appended post-completion — the P233 convention)

**RED verified:** 11 RED + 8 controls across the gate family on
the unfixed tree (r1/r2 the copy/code pair; n1 the bare-catch
wrong-201; n6 the window; p1-p5 the five docs/env surfaces; s3
the honour proof; s4 the source pin — with r3/r4, n2-n5, s1/s2 the
green controls). Two test-design flaws found and fixed mid-flight
(the P233 f3 class, both documented in the session log): the
n1/n2 idempotence-filter tautology (the winner-present world
returns at the filter — the honest shape makes the filter STALE
for one read, the f4 `_stale_once` pattern; verified by
temporarily reverting the catch to the bare form: RED for the
right reason) and the s4/p2 regex shapes (the plain-label form,
the line-wrap tolerance, the early-split marker).

**The implementation:** B1/B2 the two EXPIRED branches with their
own typed codes; B3 the `_integrity_error_is_f8_period_race`
helper (the P219 pattern) + the typed `f8_create_refused`
refusal; B4 the window widen; B5 the env seam — with the mypy
`str()` wrap discovered in-step (decouple's untyped `config()`
return trips the product ratchet's no-any-return row on
`config/ratelimits.py`'s two bare returns; the `str()` wrap is
the fix — the annotated-assignment form trips no-redef on the
dev profile's star-import redefinition).

**The fallout run (7 → 0, one straggler class):** 5 corpus-family
(expected — the bump) + the p160 F541 (two f-strings without
placeholders in the new copy — the `f` prefixes dropped) + the
P233 e-family's "immutable" assertion (the fallout run collected
the pre-edit copy — the word added to the new copy, the family
re-proven green). The corpus bump
(`scripts/bump_status_corpus_p234.py`): the manifest
4100/1314/86/5500, the README's five living rows via SPECIFIC
sweeps only (the P233 milestone entry's dated gate line
protected), the poster (11 literals + the comma-form straggler
the p228 gate itself caught), the z-sandbox SKILL sentence (the
P234 brief at 4100), the z-summary + env-settings + setup-SKILL
addenda, the DEPLOYMENT §13 RUNGLESS ladder row (the honest
ladder: no rung, no application step), the CHANGELOG 3.99.67, the
API guide 3.99.39 (the two new compute/file codes + the
`f8_create_refused` index row + the head-window widening the
p207 gate itself caught).

**The pre-existing latent tooling finding (REGISTERED, not this
wave's fallout — proven by the stash test):** the tests-tree mypy
ratchet reads 3564 vs the pinned 3441 (+123) on the PRE-CHANGE
tree; the full-tree ratchet has not been RUN since the P203-era
pin (the intervening sessions' claims were carried; the
per-module cleanliness checks were run instead). The product
ratchet is GREEN 0/0 (this wave's own +2 closed in-step by the
`str()` wrap). The ratchet's policy refuses upward re-pins; the
mechanical annotators are exhausted (4 edits of the
no-untyped-def class remain); the +123 is the semantic tail —
the annotation slice joins the forward register as its head row.

**The substrate recovery:** the pre-e2e reset REFUSED on the
drifted demo book (17 documents vs the canonical 12 — bills and
fodder the compactor does not own, stray PDPA-probe contacts);
the SKILL's recovery path executed end-to-end: the full dev-DB
reload at v1.2.75 (ON_ERROR_STOP clean, the census 141) → the
framework migrate → the §9 bootstrap → **RESET OK** (the
canonical 12/0/0/1/4 world, probe set 0/0, 0 orphans, 1417.00).

**The final matrix:** pytest **4100/4100** (run 2 the
certification re-run) · vitest 1314/1314 · tsc/eslint/ruff ×3 0 ·
mypy product 0/0 + the tests-tree ratchet RED at the REGISTERED
pre-existing 3564 (this wave's modules: ZERO) · e2e:full **86/86**
(mobile-nav 17/17 — the 25th consecutive proof) · rls_smoke 17/17
· census 42/141 · schema v1.2.75 (rungless) · badge **5500** ·
the corpus pins green · the env sweep SWEEP OK · screenshots
**2804-2813**.
