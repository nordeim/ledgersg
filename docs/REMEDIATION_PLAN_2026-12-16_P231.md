# REMEDIATION PLAN — P231 — 2026-12-16 (session 467)

## The F7-supersession wave — the register's first statutory redesign (the amendment-request lifecycle: source lineage, successive supersession, the 14-day expiry + the auditor extension) + the seam-hardening set (the refresh re-read, the tenant-middleware cutoff pin, the flake-closure family extension) + the label-truth set

The head: `56a8458f` (the session-466 log commit on top of the P230
push `ba414cec`; the codebase unchanged since P230). The environment
survived the recycle whole (PG 17 rootless with the v1.2.72 rung on
both live DBs, Redis answering PING, the :8000/:8001/:3000 trio alive
and healthy). The baseline, re-verified BEFORE any change: **pytest
4016/4017 — the single failure is `test_gst_payment_sid_seam_p173.py
::test_the_view_threads_the_callers_sid`, the SAME second-boundary
coin-flip class P230 root-caused for the `_enroll_passkey` family
(the row passes 6/6 in isolation; the full-suite run is slower
between the fixture token mint and the TOTP arm stamp, raising the
crossing probability — the p173 family rides the `_enabled_device`
helper the P230 re-mint sweep never covered; root-caused THIS
session, folded into the wave as Z4) · vitest 1314/1314 (160 files)
· tsc 0 · eslint 0 · e2e:full 86/86 with the mobile-nav family
inside (the TWENTY-FIRST consecutive live proof, NO TailwindCSS v4
bug) · rls_smoke 17/17 · census 42/141 on both DBs · schema header
v1.2.72 · the P230 gates 19/19**.

## This session's own audit (the mandated fresh-eyes pass over the P230 changes)

Two read-only Explore legs (AUDIT-1: the security seam at source —
the repoint completeness, the refresh gate, the atomic tails, the
iat guard, the gate module, the harness fix; AUDIT-2: the
Docker/docs/corpus claims vs the tree) + the operator's own source
verification + the live baseline's own find (the p173 flake). The
three independent audit reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-16_{1,2,3}.md`)
re-validated against the tree: every finding they carry is either
FIXED by P227-P230, REGISTERED below, or in the IGNORED dev/demo
posture family (the owner's standing instruction — the z_sandbox
tunnel mirrors are intentional; untouched). The findings — the
validated material for this wave:

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---------|----------|------------------------|-----------|
| Z1 | **The F7 amendment-request lifecycle (LSG9-M03, the register's #1 statutory item): NO successive supersession, NO source lineage, NO filing-time expiry.** `request_f7` idempotence returns ANY existing F7 for the period — including a terminal FILED one (report 6's live reproduction: a second request returns the already-FILED UUID; CONFIRMED at source: the `existing` query has no status filter); the table-level `UNIQUE(org_id, return_type, period_start, period_end)` (schema :914) blocks successive F7s outright; the F7 row carries NO `source_return_id` (lineage lives only in a notes string) and NO `requested_at`; `file_return` NEVER consults `filing_due_date` (an expired request stays fileable forever); `propose_f7_figures` sources the F5 with `.order_by("created_at").first()` — F5-centred (the F8→F7 lineage diverges from myTax, and an F7-corrects-F7 source is invisible to the proposal). IRAS: the F7 is due within 14 days of the request or it is deleted; the F7 replaces the previously filed F5/F7/F8 with REVISED figures; an IRAS officer may set a different deadline | Medium per the report; the register's own "each its own rung+ADR" head item | CONFIRMED at source (the request/file/propose walk + the trigger read: `enforce_gst_period_overlap` passes F7s through — only the UNIQUE bites) | B1-B6 + the gate family |
| Z2 | **The refresh-rotation TOCTOU: the row-read→mint window.** The P230 gate reads the cutoff from the row fetched ONCE at the top of `refresh_access_token` (:503) and consults it at :584; the successor mints at :633 and outstands at :651 — a six-event stamp committing between the read and the mint passes the gate and resurrects a full lineage (the successor's own next refresh passes: its iat exceeds the stamp). The window is the whole gate block (~ms), distinct from and larger than the documented same-second grace | Low (defense-in-depth; the ms-scale race) | CONFIRMED at source by AUDIT-1 | C1 + the gate row |
| Z3 | **A second, cutoff-free authentication seam: the tenant middleware.** `common/middleware/tenant_context.py:_get_authenticated_user` (:286-298) decodes the Bearer header via STOCK `AccessToken(token)` and loads the user — WITHOUT the cutoff check — then sets `request.user` and the RLS GUC. Not a bypass today (every data path re-authenticates through DRF's `CORSJWTAuthentication`), but the seam class the P230 sweep should pin: any future non-DRF view authorizing on the middleware's `request.user` would honor a revoked token. The user row is ALREADY loaded there — the check is a free attribute read | Low (defense-in-depth) | CONFIRMED at source by AUDIT-1 | C2 + the gate row |
| Z4 | **The flake-closure family extension (live-verified THIS session: the baseline run's own failure).** The P230 re-mint fix covered `_enroll_passkey` (11 sites in p139/p202/p178) but (a) the `_enabled_device` TOTP-arm helper family has the SAME shape (the p173 row: `_client_with_sid` mints → `_enabled_device` STAMPS the cutoff → the pre-arm token rides the POST — the baseline's 1/4017 failure, 6/6 pass isolated, the ~30% coin-flip under second-boundary crossings), and (b) AUDIT-1 found `_register_passkey` (p139:758 `test_the_register_view_journey`) rides the fixture token post-arm with NO re-mint hook. The `_enabled_device` family spans 13 test files; the at-risk sites are those that ride a pre-arm client token through an authenticated surface after the arm | Low (test reliability; the exact class P230 closed) | LIVE-VERIFIED (the baseline failure) + CONFIRMED at source (AUDIT-1) | C3 + the stress runs |
| Z5 | The poster's prov line names "sprint P229" under P230 figures (`docs/ledgersg_poster.html:345` — the badge tile :383 says 5,417, the stat-note :399 says 4,017, but the prov says "Figures as of sprint P229"); the p213 gate regex-CAPTURES the sprint number as group 1 but asserts only groups 2-3 — the sprint label is unpinned (the green-gate-over-stale-surface class) | Low (docs + gate) | CONFIRMED at source by AUDIT-2 | D1 |
| Z6 | The dev-sandbox SKILL intro carries 3998 (`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md:21`) — one wave stale (its own P230 notes say 4017); unpinned by p84/p213 | Low (docs) | CONFIRMED at source by AUDIT-2 | D2 |
| Z7 | DEPLOYMENT's Docker-route paragraph pins the 35-object/117-policy census pair (`docs/DEPLOYMENT.md:2454`) — seven count-generations stale (the actual pair 42/141; DEPLOYMENT's own §16 history says 42/141) | Low (docs) | CONFIRMED at source by AUDIT-2 | D3 |
| Z8 | The orchestrator's reset error path names "the P229 compose" for the `../../scripts` fix that is the P230 landing (`backend_api_service_docker.sh:358`); the docker/ runner's expect-line header says "P229 matrix" over P230 numbers (`docker/run_z_sandbox_tests.sh:39`) — two misleading era labels in operator guidance | Low (docs) | CONFIRMED at source by AUDIT-2 | D4 |
| Z9 | The p104 docstring still narrates the old hardcoded `DB_NAME=test_ledgersg_dev` shape while the re-aimed assertion pins the POSTGRES_TEST_DB form (`test_docker_backend_stack_p104.py:14`); the p110 method name `test_the_version_banner_moved_to_2_6_0` asserts v2.15.0 (`:470`) — gate hygiene | Low (gates) | CONFIRMED at source by AUDIT-2 | D5 |
| Z10 | The register's remaining statutory items re-validated at source this session: **the F8 public creation route** (LSG9-M04 — no create-F8 route in `apps/gst/urls.py`, only declare-final/retained-assets; CONFIRMED), **the payment reconciliation** (LSG9-M05 — `pay_return`'s conditional `paid_at IS NULL` write is one-shot; CONFIRMED), **the UEN claim-verification** (LSG9-M06), **the filing-governance defaults** (LSG9-M07) | REGISTERED | CONFIRMED at source | stays REGISTERED |
| Z11 | The standing register rows unchanged: the GitHub branch-protection owner action, the UX/scope notes, the per-session `revoke_session` TTL rider, the tests-tree mypy pin (3441 pinned vs ~3541 actual), the daemon-equipped Docker `up && onboard` run, the e2e cascade exposure (Y17), the P194 breach-flag TTL residual (Y18 — TTL-bounded on every surface), the refresh straddle same-second residual, the p186 load-sensitivity. The dev/demo posture family stays IGNORED per the owner's standing instruction | REGISTERED | Re-validated | stays REGISTERED |

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Legs B/C, then D)

Schema rung **v1.2.73** this wave (the F7 lineage columns + the
unique-constraint split; ADDITIVE + one constraint swap; the census
HOLDS at 42/141 — no tables, no policies).

### Leg A — the gate modules (RED first)

`tests/gst/test_f7_supersession_p231.py` (the statutory family):

- **a1 (successive supersession):** file an F5, request an F7, file
  the F7, then request AGAIN — a NEW DRAFT F7 must come back (a
  distinct UUID, `revision_no` 2, the source = the just-FILED F7).
  RED today (the idempotence query returns the terminal FILED row).
- **a2 (the lineage stamp):** the first F7 carries
  `source_return_id` = the filed source's id, `requested_at` = now,
  `revision_no` = 1. RED (the columns do not exist).
- **a3 (the active-only unique):** a second ACTIVE (DRAFT) F7 for
  the same period is refused (IntegrityError at the seam — the
  service returns the existing draft first), while the historical
  FILED F7 coexists with the new draft (the partial index). RED
  (the table-level UNIQUE refuses the historical row's successor).
- **b1 (the day-15 expiry):** an F7 whose `filing_due_date` is
  yesterday refuses at `file_return` with the typed
  `f7_request_expired`. RED (no check exists).
- **b2 (the day-14 control):** an F7 filed ON its due date succeeds.
  GREEN today (the honest control).
- **b3 (the auditor extension):** `extend_f7_deadline` moves an
  expired F7's deadline; the filing then succeeds; the evidence
  trail lands in notes. RED (the method does not exist).
- **b4 (the extension contract):** a blank reason refuses; a
  non-active (FILED) F7 refuses. RED.
- **c1 (the supersession stamping):** filing the F7 marks the SOURCE
  return AMENDED — the status, the notes line, and the
  `filing_declaration["amendments"]` entry (the `amend_return`
  shape) — in the same transaction. RED (file_return never touches
  the source).
- **c2 (the control):** filing a plain F5 stamps nothing (no source
  to supersede). GREEN today.
- **d1 (the stale-source refusal):** `request_f7` against an older
  filed return when a NEWER filed return exists for the same period
  refuses (the lineage must track myTax's latest). RED.
- **e1 (the proposal lineage):** an F8 filed for a period, an F7
  requested on it — `propose_f7_figures` sides the F8's figures
  (the F7's own `source_return_id`). RED (today: "No FILED F5
  exists").
- **e2 (the proposal fallback):** a legacy-shaped F7 row with NULL
  `source_return_id` — the proposal falls back to the LATEST filed
  return of ANY type for the period. RED.
- **f1 (the schema-source pins):** the rung section literals (the
  two partial unique indexes, the DROP CONSTRAINT, the three new
  columns in the CREATE TABLE + the rung) — the p18 source-level
  doctrine. RED.
- **f2 (the serializer exposure):** the detail serializer carries
  `source_return_id`, `requested_at`, `revision_no`. RED.

`tests/security/test_seam_hardening_p231.py` (the hardening family):

- **g1 (the refresh re-read):** the rotation consults the cutoff
  AGAIN immediately before the successor mint — a stamp landing
  between the gate's first read and the mint is honoured (the
  monkeypatched second fetch returns the post-stamp row; the typed
  refusal fires). RED.
- **g2 (the middleware cutoff pin):** a pre-cutoff token through
  the tenant middleware authenticates as ANONYMOUS (no RLS GUC, no
  request.user). RED.
- **g3 (the control):** a fresh token through the middleware still
  authenticates. GREEN today.

### Leg B — the F7 redesign (the statutory core)

- **(B1) The v1.2.73 rung** (`database_schema.sql` + the header +
  the banner + `scripts/apply_p231_rung.py`, the apply_p229
  precedent, applied to BOTH live DBs):
  `gst."return"` gains `source_return_id UUID NULL` (+ the FK
  guard), `requested_at TIMESTAMPTZ NULL`, `revision_no INTEGER
  NULL` (F7-only, 1-based per period); the table-level
  `UNIQUE(org_id, return_type, period_start, period_end)` (the
  live name `return_org_id_return_type_period_start_period_end_key`)
  is DROPPED and replaced by TWO partial uniques:
  `uq_gst_return_f5_f8_period` (the old shape, `WHERE return_type
  IN ('F5','F8')` — F5/F8 semantics byte-identical) and
  `uq_gst_return_f7_active` (`(org_id, period_start, period_end)
  WHERE return_type = 'F7' AND status IN ('DRAFT','COMPUTED',
  'REVIEWED')` — one ACTIVE F7 per period, unlimited historical).
  The P201 overlap trigger needs NO change (it passes non-F5 rows
  through). The model gains the three fields; the census HOLDS
  (columns and indexes move neither count).
- **(B2) `request_f7`:** the source must be the LATEST filed return
  for its period (a newer FILED/AMENDED return for the same window
  refuses — the myTax-lineage honesty, d1); the idempotence returns
  the existing F7 only while it is ACTIVE (DRAFT/COMPUTED/REVIEWED)
  — a terminal F7 mints a SUCCESSOR (a1); the successor stamps
  `source_return_id` = the latest filed return's id,
  `requested_at` = now, `revision_no` = (the period's F7 count) + 1
  (a2/a4 — stamped under the source row lock, race-free);
  `filing_due_date` stays localdate()+14 (the existing shape).
- **(B3) `file_return` (the F7 arm):** after the row lock, an F7
  whose `filing_due_date` < today refuses with the typed
  `f7_request_expired` (b1; the day-14 boundary: filing ON the due
  date passes — b2); the FILED write of an F7 stamps its SOURCE
  return → AMENDED in the SAME transaction (the status, the notes
  line, the declaration amendments append — the `amend_return`
  shape, c1). F5/F8 filings change nothing (c2).
- **(B4) `extend_f7_deadline`:** the service method (+ the route
  `returns/<id>/extend-f7-deadline/`, CanFileGST, the serializer
  `{new_deadline, reason}`): only an ACTIVE F7; the reason is the
  evidence trail (≥10 chars, the P179 doctrine); writes the new
  deadline + the notes line (b3/b4). The auditor exception the IRAS
  rule names — recorded on the request, not smuggled into the
  filing.
- **(B5) `propose_f7_figures`:** the source resolves via the F7's
  OWN `source_return_id` first (e1); the fallback (legacy NULL
  rows) is the LATEST FILED/AMENDED return of ANY type for the
  period (`.order_by("-filed_at", "-created_at")`, e2) — the
  F5-centred `.first()` goes.
- **(B6) The serializer + the ADR:** the detail serializer exposes
  the lineage triple (f2); `docs/ADR-P231-F7-supersession.md`
  records the design (the constraint split, the expiry semantics,
  the extension contract, the supersession stamping — the register's
  "each its own rung+ADR" demand).

### Leg C — the seam-hardening set

- **(C1) The refresh re-read:** immediately before the successor
  mint in `refresh_access_token`, the cutoff is re-read from the
  row (`values_list('access_revoked_before')` — a single indexed
  PK fetch) and the same floored STRICT-`<` refusal fires (Z2; the
  window shrinks from the gate-block span to the mint span). The
  full linearisation (a `select_for_update` on the app_user row +
  the stamp-order analysis) is REGISTERED, not taken — the deadlock
  surface (the rotation vs the stamp's sweep, opposite insert
  orders) is a heavier change than the residual it closes.
- **(C2) The tenant-middleware cutoff pin:** `_get_authenticated_
  user` — after the row load it already performs — checks the
  token's `iat` against the row's `access_revoked_before` (the
  same floored STRICT-`<` semantics); a revoked token yields the
  ANONYMOUS user (no RLS GUC) — fail-closed, the DRF layer still
  401s (Z3). The middleware never raises 401s itself (it is not an
  authn surface — the shape stays).
- **(C3) The flake-closure extension:** the at-risk
  `_enabled_device` sites (the p173/p174 view-threading family —
  the token re-minted post-arm, the P230 `_enroll_passkey` client
  doctrine) + the p139 `_register_passkey` site (Z4); the
  classification walks every `_enabled_device` file (13) and every
  `_register_passkey` file (6); the previously-flaky families get
  six consecutive stress runs each (the P230 bar).

### Leg D — the label-truth set + the docs batch

- **(D1-D5)** the seven label repairs: the poster prov line →
  "sprint P231" + the p213 gate GAINS the sprint-number assertion
  (the unpinned capture closes — Z5); the sandbox SKILL intro →
  the current count (Z6); DEPLOYMENT's Docker-route pair → 42/141
  (Z7); the orchestrator reset path → "the P230 compose" + the
  runner header → "P231 matrix" (Z8); the p104 docstring re-aim +
  the p110 method rename (Z9).
- **The corpus bump** (`scripts/bump_status_corpus_p231.py`, the
  p230 precedent): the manifest + the six corpus surfaces + the
  poster + TESTING.md + the docker/ runner expect-lines + the
  Hostinger skill + the z-sandbox SKILL/summary/env addenda —
  pytest 4017+16, the badge re-aimed.
- **CHANGELOG 3.99.64 + the API guide 3.99.36** (the F7 contract:
  successive requests, the expiry refusal + its code, the extension
  route, the supersession stamping, the serializer fields; the
  p207 route-table row for the new endpoint).
- **The `.env.example` parity re-proof** (no new env vars expected
  — the extension route reads none).
- **The screenshots** (the session-467 set, the P230 surface
  mirrored) + `docs/session_467.md` + this plan's execution record
  + the worklog entry.

## The decision register (the open questions, decided)

- **The unique-constraint split:** keep the plain shape for F5/F8
  (one per period per type, any status — the existing semantics
  byte-identical via the partial `WHERE return_type IN ('F5','F8')`)
  and free the F7 to one-ACTIVE-per-period (the historical FILED
  F7s coexist — M03's "preserve historical F7s while allowing one
  active request"). The alternative (a `superseded_by` chain column
  on the source instead of `source_return_id` on the successor) is
  rejected: the successor-owned link is write-once (the source row
  stays immutable post-filing — the statutory record's own
  doctrine), and the chain is forward-readable from it.
- **The expiry semantics:** `filing_due_date` IS the deadline (the
  column already exists; the request sets it to localdate()+14);
  filing ON the due date passes, the day after refuses (b1/b2 —
  the acceptance evidence's own boundary); the auditor exception
  UPDATES the deadline through the extension seam with an evidence
  trail (not a filing-time parameter — the deadline is a property
  of the REQUEST, and the person extending it is not the filer).
- **The revision identity:** an explicit `revision_no` column
  stamped under the source row lock (deterministic under the
  service's serialization) over a derived count (racy under
  concurrency, and unqueryable without a walk).
- **The re-read over the linearisation (Z2):** the re-read is
  deadlock-free and closes the window to the mint span; the
  `select_for_update` linearisation needs the stamp-order analysis
  (the sweep-then-stamp order in `_blacklist_all_user_tokens`
  versus the rotation's insert order — a deadlock cycle candidate).
  REGISTERED with the analysis sketch.
- **The middleware pin shape:** fail-closed ANONYMOUS (not a 401) —
  the middleware is a context seam, not an authn surface; the DRF
  layer owns the typed refusals. The check is a free attribute
  read on the row the middleware already loads.
- **The serializer exposure:** the lineage triple is READ-ONLY on
  the detail serializer (the service seam is the sole writer — the
  P229 cutoff doctrine's own shape).
- **The F8 route + the payment reconciliation + the UEN + the
  governance defaults (Z10):** each stays REGISTERED as its own
  rung+ADR wave (the F8 public route next, the P232 candidate) —
  this wave takes the register's head item only, the one-wave-
  one-rung cadence the register itself mandates.

## The verification matrix (the wave's Definition of Done)

pytest (new total = 4017 + the 16 gate rows) · vitest 1314/1314 ·
tsc 0 · eslint 0 · e2e:full 86/86 on the remediated tree ·
mobile-nav family 17/17 live (the TWENTY-SECOND consecutive proof,
NO TailwindCSS v4 bug) · rls_smoke 17/17 · the census HOLDS 42/141
on both live DBs · the schema header v1.2.73 (the rung applied to
BOTH DBs via the apply script; the p103/p158-style header gates
re-aimed) · the p18-source pins green · the p207 route gate green
over the new endpoint · the corpus pins green (the manifest + the
surfaces) · the env parity holds · the flake families six-run
clean · the screenshots set refreshed under `docs/screenshots/`
(the session-467 surface) · commit + the SSH-wrapper push, main
only.

---

## The execution record (session 467 — the plan validated, then executed)

Executed 2026-12-16, session 467, on the plan exactly as written
above, with these amendments the live runs demanded (all recorded in
`docs/session_467.md`):

- **The gate-module arithmetic:** 19 rows landed (15 statutory + 4
  hardening — the plan's 16 was the estimate; a2b the successor-
  revision row and g1b the helper-contract row joined while writing),
  measuring 16 RED + 3 GREEN controls (b2, c2, g3) on the P230 tree.
- **The rung applied + verified on BOTH live DBs** via
  `scripts/apply_p231_rung.py` (the apply_p229 precedent — the verify
  pass prints "3 columns, 2 partial uniques, 0 old constraint" per
  DB); the census HOLDS 42/141.
- **The version-gate sweep:** `scripts/reaim_version_gates_p231.py`
  re-aimed 41 assertion literals across 36 test files (the
  header/changelog pins 1.2.72 → 1.2.73; the historical docstrings
  and the P229 rung's own gates untouched).
- **The fallout discovery run (10 failures → all closed):** the p201
  overlap-exemption fixture carried a frozen 2026-02-28 F7 due date
  (an EXPIRED request under the new gate — re-aimed to a current
  window, the test's own intent unchanged); six doc-truth surfaces
  the bump's plain sweeps missed (the README/CLAUDE Database rows'
  bare v1.2.72, the backend README's schema line, DEPLOYMENT §13's
  ladder — the v1.2.72→v1.2.73 row added, the poster's meta
  description + stat-note comma forms); the two lint rows (the gate
  modules' ten ruff findings — TC001/C408/F841×2/SIM117×3/E501×3,
  all fixed); the p207 sweep-note window (widened 16000 → 20000, the
  in-step convention). The production mypy pass surfaced one
  redundant cast (closed in-step).
- **The flake-closure classification:** every `_enabled_device` file
  (13) and every `_register_passkey` file (6) walked — the at-risk
  sites are exactly five (p173 ×2, p174 ×1, p179 ×1 — the ARM-FIRST
  REORDER; p139 ×1 — the helper re-mint); the safe shapes (post-arm
  mints, AllowAny surfaces, force_authenticate, service seams)
  untouched. Six consecutive stress runs of the closed families:
  clean.
- **The rls_smoke log-channel lesson (the session-465 recurrence):**
  the post-e2e :8001 restart must verify its log file EXISTS and
  receives writes before the smoke runs — the smoke's discovery
  picked the stale pre-restart daemon log (the token grep found
  nothing) until the daemon was restarted on the canonical
  `/tmp/backend-8001.log` name.
- **The final matrix:** pytest **4036/4036** (4017 + 19) · vitest
  **1314/1314** · tsc 0 · eslint 0 · ruff 0 · mypy 0 on the changed
  files · the stress families six-run clean · e2e:full **86/86** on
  the remediated tree · mobile-nav 17/17 live (the TWENTY-SECOND
  consecutive proof, NO TailwindCSS v4 bug) · rls_smoke 17/17 ·
  census HOLDS 42/141 · schema v1.2.73 · the corpus pins green (the
  manifest 4036/1314/86/5436 via `scripts/bump_status_corpus_p231.py`)
  · the env parity holds (the wave reads ZERO new env vars) · the
  screenshots 2774-2783 (the mobile-nav pair's right-band dimming
  16.2 → 6.9 — the proven P229/P230 signature) · badge 5417 → 5436.
- **The register after:** the three remaining statutory redesigns
  (the F8 public route — the P232 candidate; the payment
  reconciliation; the UEN claim-verification) + the
  filing-governance defaults + the branch-protection owner action +
  the UX/scope notes + the revoke_session rider + the mypy pin + the
  daemon-equipped Docker run + Y17 + Y18 + the two straddle residuals
  (the same-second grace + the mint-span window, both REGISTERED with
  the linearisation sketch). The dev/demo posture family stays
  IGNORED per the owner's standing instruction.
