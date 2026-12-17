# REMEDIATION PLAN — P241 — 2026-12-17 (session 496)

## The register's next row executed: M07-deeper — the sole-filer break-glass record + the payment-seam MFA answer (the owner's instruction: "proceed with the next items in your last remediation plan as your next wave after validating the correctness of the last wave")

The head: `7502a2ff` (the owner-side commit of the session_495.md
narrative; my own P240 completion wave sits at `82e1a3c5`). The
review set (the core docs + session_493 through 495 + the P239/P240
plans + CHANGELOG + worklog) re-validated against the codebase — every
documented status row confirmed (badge 5644, AGENTS 3.99.73, CLAUDE
2.160.0, PAD 3.99.73, census **44/147**, schema v1.2.79, the manifest
pins backend 4242 / web_unit 1316 / badge_total 5644). **The last wave
validated BEFORE any change** — the full matrix re-run on this exact
tree this session: the census probe **44/147 on BOTH live DBs** · both
backend daemons PROVEN current (the P240 route answering the typed
not_authenticated 401 on :8000 and :8001) · pytest **4242/4242**
(523.8s, the canonical bare invocation) · vitest 1316/1316 · tsc 0 ·
eslint 0 · ruff ×3 0 · mypy 0/0 + the tests ratchet 3432/3432 ·
rls_smoke 17/17 as ledgersg_app on :8001 · the env sweep SWEEP OK
(45/46/0 + 1/2/0) · the Docker health self-test PASS · **e2e:full
86/86 (6.5m — the 39th consecutive mobile-nav live proof inside, NO
TailwindCSS v4 bug)**.

## The scope decision (the register's own doctrine)

The P240 register's remainder names ONE row: M07-deeper — the
sole-filer break-glass record, "explicit, time-limited, expiring,
audited, independently reviewed; a schema-rung wave, the payment-seam
MFA question rides the same ADR". One wave lands ONE rung; this wave
lands M07-deeper COMPLETELY — the rung, the break-glass lifecycle, the
filing-gate carve-out, the operator review/revocation shell, the
payment-seam MFA answer, the full matrix. With it, the four reports'
schema-rung register is EMPTY (M04-deeper P238, M05-deeper P239,
M06-deeper P240, M07-deeper P241 — every deeper row landed its own
rung). The dev/demo-posture family stays IGNORED per the owner's
standing instruction.

## ADR-P241 — the sole-filer break-glass record (the decision record)

**Context.** The four independent audit reports converge on the same
finding (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09): filing
governance permits a sole factor-less privileged filer during the
bootstrap/grace defaults — "these are explicit design choices, but
they are not a secure default for public statutory filing". P237
landed the strict deployment profile (`REQUIRE_FILING_MFA` —
production ON, dev/testing keep the P150 grandfather doctrine) and
VERIFIED-HELD the P154 count-based four-eyes gate (reviewer≠filer
enforced at ≥2 filing-capable members — the reports' "four-eyes
default-on where a second filer exists" IS this gate); P208's
`require_four_eyes_filing` knob made strict four-eyes available
org-by-org. The REMAINING gap the reports name: when strict four-eyes
IS on and the org has only ONE filing-capable member, today's only
escape is the standing org-level downgrade — "the org manager turns
the policy off" — unaudited, unexpiring, unreviewed. The reports'
recommended fix: "require an explicit time-limited sole-filer
break-glass record with expiry and independent review." Acceptance:
"reviewer==filer is refused when required; sole-filer break-glass is
explicit, expiring, and audited; ordinary single-member preparation
remains usable."

**Decision.**

1. **The rung (v1.2.80).** A NEW table `core.filing_break_glass` —
   the explicit emergency record, SEPARATE from the org policy row
   (the knob is the org's standing posture; the record is the
   per-incident evidence):
   - `reason` — the justification, required (the deliberate act's
     own words, ≤500 chars);
   - `status` ∈ ('ACTIVE', 'EXPIRED', 'REVOKED') — ACTIVE is the
     TIME-LIMITED grant (`expires_at` NOT NULL); EXPIRED the lazy
     sweep; REVOKED the operator's terminal cancellation;
   - the independent-review stamp: `reviewed_by` + `reviewed_at` +
     `review_note` (NULL until reviewed — the review is metadata on
     the record, not a status: an ACTIVE record stays usable within
     its window after review, the break-glass use-first-review-after
     doctrine);
   - `created_by` / `created_at` / `revoked_at`;
   - the RLS posture: enabled + forced, THREE org-scoped policies
     (SELECT/INSERT/UPDATE) — NO DELETE policy, NO DELETE grant (the
     record is immutable evidence, the P239/P240 precedent; the master
     §15 GRANT carries DELETE, so the rung REVOKEs it);
   - the P133-class audit trigger + `core.set_updated_at` + the
     explicit `ledgersg_app` grant;
   - the census moves **44/147 → 45/150** (one table, three
     policies — the register's third object move);
   - **the ORG-SCOPED SECURITY DEFINER expiry sweeper**
     `core.expire_stale_filing_break_glass(org_id)` — the P144
     read-only doctrine's own demand, live-probed during this wave: a
     GET's request-spanning transaction is SET TRANSACTION READ
     ONLY, and the read-only check fires on EVERY DML command —
     inside SECURITY DEFINER functions too (the probe: a direct
     UPDATE and a parameterised sweeper both refuse; the P240 sweeper
     only ever passed in GETs because its loop skipped the UPDATE
     when nothing needed sweeping — the latent 500 class, caught and
     closed below). The sweeper is org-parameterized (narrower than
     the P240 global sweep), the pinned search_path (M-6a), EXECUTE
     for the app role alone (the §19/p226 doctrine: a SECURITY
     DEFINER function never carries PUBLIC EXECUTE);
   - **the compute-only read doctrine (the P144 compliance)**: the
     GET position read WRITES NOTHING — a stale ACTIVE record
     COMPUTES to the EXPIRED display state (days_remaining 0) with
     the row untouched; the materialising sweep runs at the WRITE
     seams (the create, the filing gate, the operator shell) where
     the transaction is read-write;
   - **the P240 rider (the same seam class, caught live)**: the P240
     `get_uen_claim_position` carried the sweeper UNCONDITIONALLY —
     a stale claim + the GET would refuse the read-only transaction
     (the latent 500; it only ever passed because no API test
     carried a stale claim). The rider applies the same compute-only
     doctrine to the P240 read; the materialising sweep + the uen
     release keep running at the P240 write seams (the duplicate
     gate, the create/PATCH seams, the operator shell) — every P240
     row green, the z3 acceptance row proves the stale-claim GET
     answers 200 with the computed EXPIRED state.

2. **The break-glass lifecycle.** `create_break_glass` — the
   EXPLICIT act, with the honesty gates: refuses when the four-eyes
   knob is OFF (typed `break_glass_not_required` — no strict gate to
   break), refuses when the org has ≥2 filing-capable members (typed
   `break_glass_second_filer_available` — the second member IS the
   remedy; a break-glass can never defeat the count gate), refuses
   when an ACTIVE record already stands (typed
   `break_glass_already_active` — one live record per org), requires
   the reason (typed `break_glass_reason_required`). Lands ACTIVE
   with `expires_at` = now + the window. The window:
   `FILING_BREAK_GLASS_WINDOW_DAYS` (settings key, default **7** —
   deliberately shorter than every 14-day grace in the repo: an
   emergency grant, never a standing policy). The LAZY EXPIRY: the
   position read COMPUTES the stale record's EXPIRED state (the
   compute-only doctrine above); the materialising sweep runs at the
   write seams — the create's stale-check, the filing gate's grant
   read, the operator review/revoke — all idempotent. Every committed
   action emits its critical `AuditEventLog` row (the P126 doctrine):
   FILING_BREAK_GLASS_CREATED / FILING_BREAK_GLASS_USED /
   FILING_BREAK_GLASS_REVIEWED / FILING_BREAK_GLASS_REVOKED.

3. **The filing-gate carve-out (the sole-filer shape alone).** The
   P154/P208 gate refuses reviewer==filer when the knob is ON (any
   census) or the census ≥2 (knob off). P241: when the knob is ON,
   reviewer==filer, and the census < 2 (the org CANNOT produce a
   second filer), an ACTIVE break-glass record lets the filing
   PROCEED — and the filing emits FILING_BREAK_GLASS_USED (critical —
   the statutory record names its break-glass evidence; the
   accountability row the reports demand). Without a record, the
   refusal stands with its copy now naming the break-glass seam (the
   knob-off escape remains the org manager's standing decision,
   unchanged). The count-based gate (knob OFF) is UNTOUCHED: no
   break-glass record can open it, and creation refuses when the knob
   is off — the record never exists to open it. The MFA refusals are
   NEVER break-glass-able: the strict REQUIRE_FILING_MFA factor-less
   refusal and the step-up demand stand unconditionally (break-glass
   substitutes NO credential — the actor's own factor is the one
   thing an emergency cannot conjure).

4. **The payment-seam MFA answer (the register's own question).**
   YES — the `gst_payment` family shares the strict flag. One strict
   deployment profile governs the statutory-money family: the
   return's filing AND its settlement — `pay_return` and
   `record_allocation` both already demand the `gst_payment`
   step-up; under `REQUIRE_FILING_MFA` a factor-less PRIVILEGED actor
   now also refuses at both payment seams with the typed
   `payment_mfa_required` (the same remedy copy — enrol a factor; the
   flag stays dev/testing OFF, so the P150 grandfather doctrine and
   every e2e journey ride untouched). The rationale: the reports'
   threat ("one compromised shared account can self-review and file")
   extends to recording settlement evidence — money evidence is as
   tamper-worthy as the return itself; one flag, one bar, both
   seams. The filing seam's own `filing_mfa_required` code (P237)
   is unchanged.

5. **The API pair (the member surface).** `POST
   /api/v1/{org_id}/filing-break-glass/` (CanFileGST + the "filing"
   step-up window — the P194 central policy reuses the filing
   family's own scope, no new scope; body `{"reason": ...}`) and
   `GET /api/v1/{org_id}/filing-break-glass/` (IsOrgMember, the P210
   read doctrine — the org's members SEE the emergency posture: NONE
   / ACTIVE (days_remaining, expires_at, reason, the review stamp) /
   EXPIRED / REVOKED). NO HTTP surface for the review/revocation —
   the operator shell IS the independent-review channel (the
   mfa_unlock_totp_device / uen_claim_admin convention: the org has
   no second person to review its own break-glass BY CONSTRUCTION).
   The settings key rides base.py + the backend `.env.example` (the
   sweep moves to 46/47/0 + 1/2/0).

6. **What stays out.** No frontend change (the four-eyes toggle and
   the settings card unchanged; the break-glass journey is API +
   operator shell; the UI filing dialog renders the API's refusal
   copy as-is) · no four-eyes default flip (the P154 count gate
   already enforces reviewer≠filer where a second filer exists) ·
   no REQUIRE_FILING_MFA default change (P237's production ON
   stands) · no ACRA/Corppass integration · vitest/tsc/eslint/e2e
   hold at their P240 counts. The dev/demo-posture family stays
   IGNORED per the owner's standing instruction.

## The ToDo list

### Leg A — the rung (v1.2.80)

- [ ] RED: the schema rows in
  `tests/core/test_filing_break_glass_p241.py` — the table EXISTS
  with the contract columns (the status CHECK ∈
  ACTIVE/EXPIRED/REVOKED, `reason` NOT NULL, `expires_at` NOT NULL,
  the review stamps); the RLS posture (enabled + forced + 3 policies
  + NO delete grant + the §15 REVOKE); the census tuple **(45, 150)**;
  the FOUR vocabulary words at every action-CHECK site; the
  append_event whitelist member ('core','filing_break_glass').
- [ ] GREEN: the §P241 block in `database_schema.sql` (CREATE TABLE
  + comments + triggers + RLS + grants + the four words at all 8
  sites + the rung's own re-derive as the 9th) + the
  header/changelog/END-banner bump (v1.2.80) +
  `scripts/apply_p241_rung.py` (both live DBs, the census probe
  expecting 45/150).

### Leg B — the model + the service

- [ ] RED: the lifecycle rows — the create refusal family (knob off,
  second filer, already-active, empty reason), the create success
  (ACTIVE + the window + the audited CREATED row), the lazy expiry,
  the position states, the operator review/revoke paths (dry-run
  default, the --as-user identity, the typed refusals), the audit
  rows.
- [ ] GREEN: the `FilingBreakGlass` model (`managed=False`, the
  UENClaim precedent) +
  `apps/core/services/filing_break_glass_service.py` (create,
  position, the active-grant read with the lazy sweep, review,
  revoke) + the settings key (`FILING_BREAK_GLASS_WINDOW_DAYS`) +
  `.env.example`.

### Leg C — the filing seam + the payment seams + the API pair + the operator command

- [ ] RED: the filing rows — the sole-filer four-eyes refusal names
  the break-glass seam; the ACTIVE record lets the sole filer file
  with the USED audit row; the EXPIRED/REVOKED records refuse again;
  the two-member org refuses regardless of any record; the count gate
  (knob off) untouched; the payment rows (the strict flag refuses a
  factor-less privileged `pay_return` AND `record_allocation` with
  `payment_mfa_required`; flag off keeps the P150 doctrine); the API
  rows (the GET position member-open, the POST create's
  permission/step-up posture, the typed floors).
- [ ] GREEN: the file_return carve-out + the USED emission + the
  refusal copy; the two payment-seam strict blocks; the position +
  create views + the URL + the serializer; `manage.py
  filing_break_glass_admin` (the operator shell).

### Leg D — the matrix + the corpus + the docs

- [ ] The full matrix on the remediated tree (both backend daemons
  RESTARTED first, then PROVEN current — the census 45/150 both DBs,
  the fresh-boot ON_ERROR_STOP proof, the new route answering):
  pytest (the expected corpus-pin family — the THIRD census move
  re-aims every 44/147 + v1.2.79 pin — re-pinned in-step, then
  green) · vitest 1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 +
  the tests ratchet (the new module fully annotated) · rls_smoke
  17/17 · e2e:full 86/86 (the 40th consecutive mobile-nav live
  proof) · the env sweep (46/47/0 + 1/2/0) · the Docker health
  self-test (the constants 45/150 + the four new words in the merged
  audit vocabulary fakes).
- [ ] The corpus re-pin (`scripts/p241_repin_corpus.py`) + the corpus
  bump (`scripts/bump_status_corpus_p241.py`): backend 4242 →
  4242+N, the badge re-aims, every corpus-truth surface follows
  (AGENTS/PAD/CLAUDE headers + Test-Coverage rows + breakdown
  tables, the README badge + Backend-Suite + Database rows, the API
  guide 3.99.46 PREPEND + the p207 head assertions, the poster,
  TESTING.md, DEPLOYMENT §7 + the §4 verify comment + the §13
  ladder's v1.2.80 row, the Hostinger figures, the docker runner
  expect-lines + docker/README, the z-summary addendum, the
  z-sandbox SKILL, the dev-sandbox SKILL — the p91 convention6 gate;
  CHANGELOG 3.99.74).
- [ ] The screenshots on the remediated :3000/:8000 pair under
  `docs/screenshots/` (the session-496 set); the worklog (Session 496
  prepended) + `docs/session_496.md` + this plan.

## The acceptance evidence (the reports' own list)

reviewer==filer is REFUSED when required (the count gate at ≥2
members and the strict knob's no-record shape both keep refusing) ·
the sole-filer break-glass is EXPLICIT (the reason, the deliberate
POST, the critical CREATED row), EXPIRING (the 7-day window, the lazy
flip), AUDITED (CREATED / USED / REVIEWED / REVOKED, all critical)
and INDEPENDENTLY REVIEWED (the operator review stamp + the
revocation channel — the org has no second reviewer by construction)
· ordinary single-member preparation remains usable (the
compute/review journey untouched; a knob-off single-filer org never
needs the record) · the payment seams share the strict bar under
REQUIRE_FILING_MFA (the typed payment_mfa_required at both seams) ·
the P237 floor rows stay green (filing_mfa_required unchanged) · the
P154/P208 floor rows stay green (the count gate + the strict knob
unchanged) · the RLS smoke green under the app role (the record's
writes ride the org tenant context).
