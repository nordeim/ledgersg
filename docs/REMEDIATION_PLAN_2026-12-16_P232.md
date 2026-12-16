# REMEDIATION PLAN — P232 — 2026-12-16 (session 469)

## The F8-creation-route wave (the register's head statutory item — LSG9-M04: the publicly-unreachable final return + the filing-completeness gate) + the P231-regression repair set (the AMENDED-source stamp crash, the expired-F7 remedy, the extension validation) + the seam-hygiene set

The head: `07a3250c` (the session-468 log commit on top of the P231
push `f8fb0cd6`; the codebase unchanged since P231). The environment
survived the recycle whole (PG 17.12 rootless with the v1.2.73 rung
on both live DBs — the F7 partial uniques verified present; Redis
answering PING; the :8000/:8001/:3000 trio alive and healthy). The
baseline, re-verified BEFORE any change: **pytest 4036/4036 (8:09,
zero failures — no live flake this session) · vitest 1314/1314 (160
files) · tsc 0 · eslint 0** · census 42/141 policies on both DBs ·
schema header v1.2.73 · the P231 gates 19/19 (inside the 4036).

## This session's own audit (the mandated fresh-eyes pass over the P231 changes)

Two read-only Explore legs (AUDIT-1: the F7 statutory seam at source —
the request/file/extend/proposal walk, the stamp vs the immutability
trigger, the schema rung vs the apply script, the gate modules, with
runtime probes against the live test DB; AUDIT-2: the corpus truth
across all 15 status surfaces + the F8-route scoping for this wave)
+ the operator's own source verification of every finding below. The
three independent audit reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-16_{1,2,3}.md`)
re-validated against the tree: every finding they carry is either
FIXED by P227-P231, REGISTERED below, or in the IGNORED dev/demo
posture family (the owner's standing instruction — the z_sandbox
tunnel mirrors are intentional; untouched). The corpus truth holds
everywhere (AUDIT-2: zero stale counts on all 15 surfaces — the P231
bump was complete; only attribution/version-cell lag remains). The
findings — the validated material for this wave:

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---------|----------|------------------------|-----------|
| Z1 | **The AMENDED-source supersession stamp CRASHES (a P231 regression): the documented amend-then-F7 lifecycle now 500s.** `request_f7` explicitly accepts an AMENDED source (the P158 doctrine: "the REVISED figures ride the F7 flow"), but `file_return`'s P231 stamp writes the AMENDED source row (status→AMENDED, notes, declaration append) — and the §11e immutability trigger `prevent_filed_return_mutation` sanctions ONLY `OLD.status='FILED' AND NEW.status='AMENDED'` (plus the one-shot payment write). An AMENDED→AMENDED evidence append matches no sanctioned clause → `RAISE EXCEPTION` → the whole filing transaction rolls back as an unhandled 500. The pre-P231 flow filed cleanly (the source was never touched). The ADR's own assumption ("the source is FILED at stamp time") never covered the AMENDED case; the p231 gate family has no AMENDED-source row — which is how this shipped | High (a statutory filing flow is dead-ended; every retry fails identically) | RUNTIME-CONFIRMED by AUDIT-1 (the live trigger exception captured on the test DB) + source read this session | C1 + the v1.2.74 rung |
| Z2 | **The F8 final-return creation route is externally unreachable (LSG9-M04's headline — the register's own P232 candidate).** `create_f8_final` exists and is tested (31 call sites, all tests) but NO route invokes it: `gst/urls.py` exposes retained-assets + declare-final only. The web's only deregistration surface (the org-level GST toggle) neither sets `gst_dereg_date` nor creates the F8. A real deregistration journey cannot start publicly | Medium (statutory; the audit: "a real deregistration journey cannot be completed publicly") | CONFIRMED at source by AUDIT-2 (the 22-route enumeration) + this session's walk | B1-B3 + the gate family |
| Z3 | **The F8 filing-completeness gate is absent: unresolved declarations CAN file.** `file_return`'s F8-conditional gate covers outstanding F5s only; the retained-asset declaration is optional at filing (`build_final_return_checklist` is explicitly `never_blocks_filing`). The audit's acceptance line: "require explicit zero/exception declaration or complete schedule … unresolved declarations cannot file" | Medium (statutory) | CONFIRMED at source by AUDIT-2 + this session's read of the file gate | B4 + the gate rows |
| Z4 | **The declaration staleness hole (found this session's source walk): the schedule can mutate UNDER a standing declaration.** `add_retained_asset`/`remove_retained_asset` reset the review stamps (`_reset_f8_review_on_mutation`) but NEVER void `retained_asset_declaration` — declare none=true (empty schedule) → add an asset → the contradictory declaration survives → (with Z3's gate) a contradictory F8 files | Medium | CONFIRMED at source this session | B5 + the gate rows |
| Z5 | **The expired-F7 "fresh request" remedy is UNDELIVERABLE (a P231 gap): `request_f7` returns the same dead DRAFT forever.** The `f7_request_expired` refusal tells the operator "Request a fresh F7 for the period" — but the active-only idempotence query matches the expired row (still DRAFT), so the re-request returns the SAME expired request. IRAS's own model ("the request is deleted after 14 days") is unimplemented; the only working escape is the extension seam | Medium (the refusal copy names a no-op remedy) | RUNTIME-CONFIRMED by AUDIT-1 (the probe: `again.id == first.id`) + source read | C2 + the v1.2.74 rung |
| Z6 | **`extend_f7_deadline` accepts PAST deadlines** — a backdated "extension" (an operator typo, a mis-keyed officer direction) is accepted and immediately bricks the request window (`f7_request_expired` on the next filing attempt); unlimited, uncapped | Low | RUNTIME-CONFIRMED by AUDIT-1 + source read | C3 |
| Z7 | **The middleware cutoff pin misses the session-authenticated path.** `_get_authenticated_user` early-returns Django's session-authenticated `request.user` BEFORE the P231 cutoff consult (the Bearer branch only). The API is JWT-only and password changes invalidate sessions via the auth-hash, but the other five cutoff events (passkey arm/remove, email reset…) leave a dev-admin session riding a revoked lineage | Low (defense-in-depth; the Z3-class seam P231 itself named) | CONFIRMED at source by AUDIT-1 + this session's read | C4 |
| Z8 | **The "read-only" lineage triple is only 1/3 enforced on the serializer** — `source_return_id` is a `ReadOnlyField`, but `requested_at`/`revision_no` are WRITABLE ModelSerializer fields (introspected live). Latent only (every current use is output-only), but the ADR claims "read-only (the service seam is the sole writer)" | Low | CONFIRMED by live field introspection (AUDIT-1) | C5 |
| Z9 | **Fresh installs get a DUPLICATE FK on `source_return_id` with conflicting ON DELETE semantics** — the CREATE TABLE's inline `REFERENCES` lands auto-named (`NO ACTION`) and the rung's name-guarded DO-block adds `fk_gst_return_source_return` (`SET NULL`); fresh vs upgraded hosts diverge (the live DBs carry only the named one) | Low | CONFIRMED on a scratch-DB fresh load (AUDIT-1) | the rung + C6 |
| Z10 | **The stamp's `previous_status` is hardcoded `"FILED"`** even when the source was already AMENDED (wrong evidence the moment Z1's fix lands); the same literal in `amend_return` is correct by construction (FILED→AMENDED is its own flow) | Low | CONFIRMED at source (AUDIT-1 LOW-4) | C1 (in-step) |
| Z11 | **The label-truth residue:** README's backend rows attribute the +19 to "the P230 seam-completion wave" under the 4036 count (one wave behind — the +19 was P231's); the README/CLAUDE version cells drift (v0.9.3 / v0.9.6 vs the pyproject's 1.0.0); the extend-f7-deadline route has ZERO HTTP-level gate rows (service+serializer only — the route's CanFileGST wiring and typed 400 envelopes unpinned) | Low (docs + gate hygiene) | CONFIRMED at source by AUDIT-2 + AUDIT-1 INFO-2 | D1-D3 |
| Z12 | **The register re-validated at source this session:** M04's deeper pieces (the retained-asset exact-box compute into Boxes 1/6, the cross-cancellation-supplies inclusion, the outstanding-PAYMENTS gate — the returns gate exists), M05 (the payment reconciliation), M06 (the UEN claim-verification), M07 (the filing-governance defaults) + the standing rows (the branch-protection owner action, the UX/scope notes, the revoke_session rider, the tests-tree mypy pin, the daemon-equipped Docker run, Y17, Y18, the refresh straddle + mint-span residuals, the p186 load-sensitivity). The dev/demo posture family stays IGNORED per the owner's standing instruction | REGISTERED | Re-validated | stays REGISTERED |

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Legs B/C, then D)

Schema rung **v1.2.74** this wave (THREE additive pieces; the census
HOLDS at 42/141 — no tables, no policies): (1) the immutability
trigger's evidence-append clause (Z1), (2) the status CHECK widening
('EXPIRED' — Z5), (3) the CREATE TABLE FK dedup (Z9).

### Leg A — the gate modules (RED first)

`tests/gst/test_f8_creation_route_p232.py` (the statutory family):

- **a1 (the route creates):** POST `returns/create-f8/` on a
  dereg-ready org (gst_dereg_date set, no outstanding F5s) → 201, an
  F8 DRAFT row with the statutory segment + the checklist notes
  line. RED (the route 404s today).
- **a2 (the step-up gate):** an MFA-enabled actor WITHOUT a fresh
  `gst_registration` window → the typed step-up 403. RED.
- **a3 (the control):** the same actor AFTER the step-up ceremony →
  201. RED (rides the route).
- **a4 (the dereg-date precondition):** no `gst_dereg_date` → the
  typed refusal (the service's existing gate, surfaced via the
  route). RED (the route).
- **a5 (the outstanding-F5s refusal):** unfiled F5s ≤ dereg → the
  typed `outstanding_returns_unfiled`. RED (the route).
- **a6 (the permission set):** a viewer (no CanFileGST) → 403; an
  org-outsider → 403. RED (the route).
- **a7 (the idempotence):** a second POST returns the SAME F8 (the
  service's own contract). RED (the route).
- **b1 (the declaration file gate):** file an F8 with a NULL
  declaration → the typed `retained_assets_undeclared` refusal. RED
  (filing succeeds today).
- **b2 (the control):** declare none=true (empty schedule) → file →
  succeeds. GREEN today (the honest control — and the gate's own
  zero-asset path).
- **b3 (the staleness closure):** declare → ADD an asset → the
  declaration is VOID (NULL) → filing refuses `retained_assets_
  undeclared` again. RED (the contradictory declaration survives
  today and files).
- **b4 (the re-declare remedy):** after b3, re-declare over the new
  schedule → file succeeds. RED (rides b3).
- **b5 (the schema-source pins):** the v1.2.74 rung section
  literals (the trigger's evidence-append clause, the widened CHECK
  carrying 'EXPIRED', the CREATE TABLE's plain `source_return_id
  UUID` — no inline REFERENCES) — the p18 source-level doctrine. RED.

`tests/gst/test_f7_repairs_p232.py` (the regression-repair family):

- **c1 (the AMENDED-source filing — Z1's headline):** F5 FILED →
  `amend_return` (FILED→AMENDED, the documented P158 flow) →
  `request_f7` on the AMENDED source → file the F7 → SUCCEEDS; the
  source's declaration carries the supersession evidence with
  `previous_status: "AMENDED"` (Z10's honest capture). RED (the raw
  trigger 500 today).
- **c2 (the FILED-source control):** the p231 c1 contract re-asserted
  through this module's own fixture (FILED source → stamp) — GREEN
  today and after.
- **c3 (the expired-request retirement — Z5):** an ACTIVE F7 whose
  `filing_due_date` is yesterday → `request_f7` again → a NEW F7
  comes back (a distinct UUID, `revision_no` 2, a fresh 14-day
  window), the old row is EXPIRED (the tombstone status + the notes
  line). RED (the same UUID returns today).
- **c4 (the tombstone's own control):** the retired row refuses at
  `file_return` (the not-in-FILEABLE refusal naming 'EXPIRED'); the
  lister still shows it (the honest history). RED (the status does
  not exist today).
- **c5 (the extension validation — Z6):** `extend_f7_deadline` with
  a PAST date → the typed `invalid_deadline` refusal; a
  future-but-shortening date is ALLOWED (the officer's direction
  governs — the evidence trail records it). RED.
- **c6 (the serializer triple — Z8):** field introspection — all
  three lineage fields read-only. RED.
- **d1 (the middleware session-path pin — Z7):** a session-
  authenticated `request.user` whose row carries a non-NULL
  `access_revoked_before` → `_get_authenticated_user` yields
  ANONYMOUS. RED.
- **d2 (the extend-route HTTP wiring — Z11):** POST the route via
  the API client — the CanFileGST 403 for the viewer + the typed
  400 envelopes (the past deadline → `invalid_deadline`; the blank
  reason → `extension_reason_required`). RED (no route-level rows
  exist; the past-deadline validation is new).
- **d3 (the model/STATUSChoices pin):** the model's STATUS_CHOICES
  carries ("EXPIRED", "Expired") — the source-level pin. RED.

### Leg B — the F8 public creation route (the statutory core)

- **(B1) The route + the view:** `POST /api/v1/{org_id}/gst/
  returns/create-f8/` — `GSTReturnCreateF8View` with
  `[CORSJWTAuthentication]` + `[IsAuthenticated, IsOrgMember,
  CanFileGST]` (the F8 family's own permission set, the
  declare-final/retained-assets posture), an empty request body, the
  `GSTReturnDetailSerializer` 201 response. The URL sits beside the
  returns group (the uuid converter keeps `create-f8/` from ever
  matching the `<uuid:return_id>` patterns).
- **(B2) The service threading:** `create_f8_final` gains the
  optional `actor_id`/`actor_sid` keywords (the declare-final
  precedent); when threaded (the ROUTE always threads), the
  `gst_registration` step-up gate fires AFTER the org row read (no
  TOCTOU) — the deregistration journey's OWN scope (the org toggle
  and the final return's creation share the one ceremony; the P218
  scope-stamping doctrine keeps every other scope out). The 31
  existing test call sites (service-level, actor-less) are
  untouched — the opt-in contract the declare-final seam itself
  uses.
- **(B3) The API-guide contract:** the route documented in
  `API_CLI_Usage_Guide.md` 3.99.37 (the p207 route gate walks the
  guide — the row lands with the doc, Leg D).
- **(B4) The filing-completeness gate:** `file_return` gains the
  F8-conditional declaration gate (beside the outstanding-F5s gate,
  under the row lock): a NULL `retained_asset_declaration` refuses
  with the typed `retained_assets_undeclared` — "the explicit
  zero/exception declaration or the complete schedule" the audit
  demands. The declaration cross-checks themselves are
  declare-final's own (already typed + tested); the gate closes the
  filing seam only.
- **(B5) The staleness closure:** `add_retained_asset`/
  `remove_retained_asset` VOID the standing declaration (NULL + the
  notes evidence line: "the schedule changed — the prior final-
  return declaration is void; re-declare before filing") — the
  `_reset_f8_review_on_mutation` class applied to the declaration:
  the certification dies with the evidence it certified. The write
  lands on a DRAFT/COMPUTED row (pre-statutory — no trigger
  interplay).

### Leg C — the P231-regression repairs + the seam hygiene

- **(C1) The stamp repair (Z1/Z10):** the stamp captures
  `previous_status` from the source row BEFORE the mutation (Z10),
  and the v1.2.74 rung extends `prevent_filed_return_mutation` with
  the sanctioned AMENDED-row evidence-append clause: `OLD.status =
  'AMENDED' AND NEW.status = 'AMENDED'` with only
  `(notes, filing_declaration, updated_at)` changed — the SAME
  evidence-append class the P151/M-02 clause sanctions for the
  FILED→AMENDED transition (no figure mutation, no status change,
  append-only evidence). The statutory trail survives; the
  amend-then-F7 lifecycle files.
- **(C2) The expired-request retirement (Z5):** `request_f7`'s
  idempotence query retires an expired ACTIVE F7 first (the
  `filing_due_date < localdate()` row: status → 'EXPIRED' + the
  notes line — the tombstone, NOT a delete: the revision history
  survives, the statutory-record doctrine holds) and mints the
  SUCCESSOR (the fresh 14-day window). The `f7_request_expired`
  message's "request a fresh F7" remedy becomes TRUE. The lazy form
  (the retirement fires at re-request, the only consumer that
  cares) — no beat task; the file gate already refuses the expired
  row under either status.
- **(C3) The extension validation (Z6):** `extend_f7_deadline`
  refuses `new_deadline < timezone.localdate()` with the typed
  `invalid_deadline`; a future date is accepted whatever the
  previous deadline (the officer's direction, the evidence trail).
- **(C4) The middleware session-path pin (Z7):** the early-return
  path (Django's session-authenticated `request.user`) consults the
  user row the request already carries: a non-NULL
  `access_revoked_before` yields ANONYMOUS — fail-closed (a session
  predates the revocation-event model; the auth-hash covers password
  changes only). No session timestamp is invented.
- **(C5) The serializer triple (Z8):** `Meta.read_only_fields`
  carries the lineage triple — the ADR's own claim, enforced.
- **(C6) The CREATE TABLE FK dedup (Z9):** the schema source's
  CREATE TABLE drops the inline `REFERENCES` on `source_return_id`
  (the rung's named `fk_gst_return_source_return` DO-block is the
  sole FK — SET NULL semantics everywhere, fresh installs and
  upgraded hosts identical).

### Leg D — the label-truth set + the docs batch + the corpus bump

- **(D1) The version-gate sweep** (`scripts/reaim_version_gates_
  p232.py`, the p231 precedent): the header/changelog pins 1.2.73 →
  1.2.74 across the ~36-file gate set.
- **(D2) The label repairs:** README's backend rows (the +19
  attribution → P231; the version cells → the pyproject's 1.0.0);
  the CLAUDE version cell re-aimed.
- **(D3) The corpus bump** (`scripts/bump_status_corpus_p232.py`,
  the p231 precedent): the manifest + the six corpus surfaces + the
  poster + TESTING.md + the docker/ runner expect-lines + the
  Hostinger skill + the z-sandbox SKILL/summary/env addenda — pytest
  4036+the gate rows, the badge re-aimed.
- **(D4) CHANGELOG 3.99.65 + the API guide 3.99.37** (the F8
  creation-route contract + the declaration file gate + the F7
  repair contracts: the AMENDED-source filing, the expired-request
  retirement, the extension validation; the p207 route-table row).
- **(D5) The DEPLOYMENT.md batch:** the §13 ladder row (v1.2.73 →
  v1.2.74) + the fresh-host step-by-step guide's verification (the
  git-clone → run flow re-walked) + the Docker-route paragraphs
  re-aimed at the remediated state.
- **(D6) The Docker batch (the owner's spec):** the backend
  contained-stack configs (`apps/backend/docker-compose.yml`,
  `docker-initdb/02-test-db.sh`, `backend_api_service_docker.sh`,
  `tests/check_docker_health.py`) reviewed and re-aimed at the
  remediated state (the v1.2.74 rung loads through the initdb chain
  — the fresh-volume path gains Z9's deduped FK truth); the docker/
  z-sandbox mirror configs (`docker-compose-z-dev-sandbox.yml`,
  `README.md`, `z-sandbox-tests-execution_SKILL.md`,
  `run_z_sandbox_tests.sh`, `env_settings_explained.md`,
  `z_sandbox_last_refresh_summary.md`) re-aimed at the P232 matrix.
- **(D7) The `.env.example` parity re-proof** (no new env vars
  expected — the route reads none).
- **(D8) The screenshots** (the session-469 set, the P231 surface
  mirrored: the 10-shot set incl. the mobile-nav pair + the
  dimming-signature verification) + `docs/session_469.md` + this
  plan's execution record + the worklog entry.

## The decision register (the open questions, decided)

- **The trigger extension over the skip (Z1):** the stamp could skip
  AMENDED sources entirely (status already correct) — but the
  supersession EVIDENCE (the declaration's amendments append, the
  notes line) is the statutory trail the P151 doctrine itself
  sanctifies ("the amendments array is PART of the amendment
  transition's own evidence"). The narrow append-only clause (no
  figures, no status change) is the same class the trigger already
  sanctions; the skip would silently lose the F7 linkage on the
  corrected record.
- **The 'EXPIRED' tombstone over the delete (Z5):** IRAS says "the
  request is deleted" — but the revision history (`revision_no` =
  the period's F7 count) and the statutory-record doctrine both
  demand the row survive. The tombstone status (a new CHECK value +
  the notes line) preserves the history; a DELETE would deflate the
  revision count and orphan the audit trail. The lazy retirement
  (at re-request) over a beat task: the only consumer that needs
  the tombstone is the re-request itself; the file gate refuses the
  expired row under either status (the `f7_request_expired` gate
  fires on DRAFT-expired; the not-in-FILEABLE gate on EXPIRED).
- **The `gst_registration` step-up scope (B2):** the F8 creation is
  the deregistration journey's own statutory step — the org toggle
  (the DELETE /organisations/{id}/gst/ seam) and the final return's
  creation share the ONE ceremony (the P218 scope-stamping doctrine
  would otherwise force a second step-up 30 seconds after the
  first). The alternative (a new `gst_final_return` scope) is
  rejected: operator-hostile, no security gain inside the 5-minute
  window.
- **The optional actor threading (B2):** the declare-final
  precedent (`actor_id=None` default) over the file_return
  mandatory shape — the 31 test call sites are fixtures, and the
  ROUTE (the audit's actual demand) always threads the actor. A
  future service-level caller skipping the actor is the registered
  residual, same class as declare-final's own.
- **The declaration void over the recompute (Z4/B5):** voiding the
  declaration on schedule mutation (the operator re-declares over
  the new schedule — a two-call remedy) over re-deriving the
  declaration server-side (the declare-final cross-checks are the
  OPERATOR's attestation; a server-side re-derive would forge the
  attestation the statutory record demands).
- **The future-shortening allowance (C3):** a past date bricks the
  window (refused); a future-but-shortening date is the officer's
  own direction (allowed, the evidence trail records the
  previous → new pair). Refusing shortening would second-guess the
  IRAS officer the seam exists to serve.
- **The session-path pin's semantics (C4):** any non-NULL
  `access_revoked_before` kills the session path (fail-closed) —
  no session-creation timestamp is invented to mirror the JWT-iat
  floored comparison; the auth-hash already covers password
  changes, the five other cutoff events get the anonymous path.
- **The M04 deeper pieces (Z12):** the retained-asset exact-box
  compute (Boxes 1/6), the cross-cancellation supplies, the
  outstanding-payments gate — each stays REGISTERED as its own
  wave (the one-wave-one-rung cadence the register itself
  mandates); this wave takes the route + the completeness gate
  (the audit's own "externally unreachable" + "unresolved
  declarations cannot file" pair).

## The verification matrix (the wave's Definition of Done)

pytest (new total = 4036 + the gate rows) · vitest 1314/1314 ·
tsc 0 · eslint 0 · e2e:full 86/86 on the remediated tree ·
mobile-nav family 17/17 live (the TWENTY-THIRD consecutive proof,
NO TailwindCSS v4 bug) · rls_smoke 17/17 · the census HOLDS 42/141
on both live DBs · the schema header v1.2.74 (the rung applied to
BOTH DBs via the apply script; the p103/p158-style header gates
re-aimed) · the p18-source pins green · the p207 route gate green
over the new endpoint · the corpus pins green (the manifest + the
surfaces) · the env parity holds · the screenshots set refreshed
under `docs/screenshots/` (the session-469 surface) · commit + the
SSH-wrapper push, main only.

---

## The execution record (session 469 — the plan validated, then executed)

Executed 2026-12-16, session 469, on the plan exactly as written
above, with these amendments the live runs demanded (all recorded in
`docs/session_469.md`):

- **The gate-module arithmetic:** 25 rows landed (13 statutory-F8 +
  11 repairs + the p228 code-identity invariant — the plan's 24 was
  the estimate; the trigger's rung re-application needed its own
  multi-definition enumeration + the bodies-stay-identical invariant),
  measuring 20 RED + 4 GREEN controls (b2, b4, c2, d1b) on the P231
  tree.
- **The rung applied + verified on BOTH live DBs** via
  `scripts/apply_p232_rung.py` (the apply_p231 precedent — the verify
  pass prints "evidence-append clause, widened CHECK, sole named FK"
  per DB); the census HOLDS 42/141; the fresh-install path re-proven
  on a scratch DB (FRESH LOAD OK — one named FK, the widened CHECK).
- **The p119 doctrine collision (the live run's own find):** the
  plan's broad evidence-append clause (the row-minus comparison only)
  let a raw `SET notes = 'TAMPERED'` through on an AMENDED row — the
  P119 immutability gate caught it. The clause is APPEND-ONLY at the
  DB level: `NEW.notes LIKE (COALESCE(OLD.notes,'') || '%')` (the
  notes can only GROW) + `OLD.filing_declaration <@ NEW.filing_
  declaration` (JSONB containment) + the NULL-pair-stays-NULL rule.
  A rewrite is refused; the service's stamp passes.
- **The p158 raw-scan lesson (a NEW class this session):** an
  apostrophe in a schema COMMENT line breaks the RS-AT gate's
  raw-text quote-pairing for everything after it — schema comments
  stay apostrophe-free now (the rule recorded in the sandbox SKILL's
  P232 notes).
- **The flake-closure extension (the fallout run's own live find):**
  the p142 passwordless family rode the SAME second-boundary coin
  flip — the `_register_passkey` helper + the SHARED
  api_client/auth_client fixture instance carried the dead pre-arm
  token into the passwordless BEGIN. Live-reproduced 3/6 on the
  CLEAN P231 tree (a pre-existing latent flake, NOT P232 fallout);
  the P230 re-mint doctrine applied to the helper: 8/8 stress clean.
- **The fallout discovery run (17 failures → all closed):** the
  p158/p119 rows above; the corpus-bump family (the bump script +
  the comma-form/cell-form stragglers the plain sweeps miss); the
  p228 multi-definition enumeration (the +1 invariant row that moved
  the count to 4061); the p207 sweep-note window (the 3.99.37 entry
  pushed the P215 note to byte 20356 — widened 20000 → 24000, the
  in-step convention); the p142 flake (the doctrine fix).
- **The final matrix:** pytest **4061/4061** (4036 + 25) · vitest
  **1314/1314** · tsc 0 · eslint 0 · ruff 0 · mypy 0 on the changed
  files · e2e:full **86/86** on the remediated tree (the restarted
  :8000/:8001 pair) · mobile-nav 17/17 live (the TWENTY-THIRD
  consecutive proof, NO TailwindCSS v4 bug) · rls_smoke 17/17 ·
  census HOLDS 42/141 · schema v1.2.74 (the rung applied + verified;
  the version-gate sweep re-aimed 41 assertion literals across 36
  files via `scripts/reaim_version_gates_p232.py`) · the corpus pins
  green (the manifest 4061/1314/86/5461 via
  `scripts/bump_status_corpus_p232.py`) · the env parity holds (the
  wave reads ZERO new env vars) · the screenshots 2784-2793 (the
  mobile-nav pair's right-band dimming 20.5 → 13.7 — the proven
  P229/P230/P231 signature) · badge 5436 → **5461**.
- **The register after:** the M04 deeper pieces (the retained-asset
  exact-box compute into Boxes 1/6, the cross-cancellation supplies,
  the outstanding-payments gate) + the payment reconciliation (M05)
  + the UEN claim-verification (M06) + the filing-governance
  defaults (M07) + the standing rows (the branch-protection owner
  action, the UX/scope notes, the revoke_session rider, the mypy
  pin, the daemon-equipped Docker run, Y17, Y18, the two straddle
  residuals). The dev/demo posture family stays IGNORED per the
  owner's standing instruction.
