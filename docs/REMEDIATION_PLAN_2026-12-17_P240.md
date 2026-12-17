# REMEDIATION PLAN — P240 — 2026-12-17 (session 494)

## The register's next row executed: M06-deeper — the claim-then-verify UEN lifecycle (the owner's instruction: "proceed with the next items in your last remediation plan as your next wave")

The head: `d7607313` (the owner-side commit of the session_493.md
narrative; my own P239 allocation-ledger wave sits at `89d5d440`). The
review set (the core docs + session_491 through 493 + the P238/P239
plans + CHANGELOG + worklog) re-validated against the codebase — every
documented status row confirmed (badge 5619, AGENTS 3.99.72, CLAUDE
2.159.0, PAD 3.99.72, census **43/144**, schema v1.2.78, the manifest
pins backend 4217 / web_unit 1316 / badge_total 5619). **The last wave
validated BEFORE any change** — the full matrix re-run on this exact
tree this session: pytest **4217/4217** (the canonical bare invocation)
· vitest 1316/1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 +
3432/3432 · rls_smoke 17/17 · **e2e:full 86/86** (6.2m — the 37th
consecutive mobile-nav live proof inside, NO TailwindCSS v4 bug) ·
the env sweep SWEEP OK (44/45/0 + 1/2/0) · the Docker health self-test
PASS · the live census probe 43/144 on BOTH live DBs.

## The scope decision (the register's own doctrine)

The P239 register's remainder names two schema-rung rows: M06-deeper
(the claim-then-verify UEN lifecycle), M07-deeper (the sole-filer
break-glass record) — "each its own rung+ADR wave". One wave lands ONE
rung; the register's recommended next row — M06-deeper — is this
wave, executed COMPLETELY: the rung, the claim lifecycle, the lazy
expiry release, the operator verification/transfer path, the
release-on-deactivation, the full matrix. M07-deeper stays REGISTERED.
The dev/demo-posture family stays IGNORED per the owner's standing
instruction.

## ADR-P240 — the claim-then-verify UEN lifecycle (the decision record)

**Context.** The four independent audit reports converge on the same
finding (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08): the UEN is
globally unique before any entity-ownership verification — a first
registrant can squat a legitimate entity's UEN forever, callers can
probe which UENs are registered, the deactivated probe org still holds
its UEN, and "recovery requires operator intervention with no
auditable product path". P237 landed the neutral duplicate copy (the
existence-oracle disclosure retired on all three sites) and
REGISTERED the lifecycle as its own rung. The reports' recommended
fix: "Introduce claim-then-verify ownership, neutral unauthenticated
errors, time-limited reservations, and audited dispute/transfer
handling. Preserve duplicate protection without making it an
existence oracle." Acceptance: "Unauthenticated duplicates are
neutral; unverified claims expire; verified ownership transfers only
with evidence and audit; legitimate recovery works without database
edits." LSG11-M04's own three lines: "Separate 'claimed' from
'verified' UEN. Reserve globally only after verification. … Release
the UEN on org deactivation."

**Decision.**

1. **The rung (v1.2.79).** A NEW table `core.uen_claim` — the
   reservation lifecycle's own evidence trail, SEPARATE from the
   org row's identity columns (the statutory identity never rewrites;
   the claim records WHO holds the reservation, WHEN it expires, and
   WHAT evidence verified it):
   - `uen` — the claimed UEN (normalised at the service, the P16
     doctrine); `entity_name` — the claimed entity's registered name
     (the evidence basis the operator verifies against);
   - `status` ∈ ('PENDING', 'VERIFIED', 'EXPIRED', 'RELEASED',
     'TRANSFERRED') — PENDING is the TIME-LIMITED reservation
     (`expires_at` NOT NULL); VERIFIED is the standing reservation
     (evidence + verified_by + verified_at); EXPIRED/RELEASED/
     TRANSFERRED are terminal releases;
   - `evidence_reference` — the ownership evidence (the ACRA BizFile
     extract reference etc.) recorded at verification/transfer;
   - `supersedes_claim_id` — the transfer chain (the successor claim
     names the claim it supersedes — the P239
     reverses_allocation_id convention; the mistaken row's evidence
     is retained, its reservation drops);
   - the RLS posture: enabled + forced, THREE org-scoped policies
     (SELECT/INSERT/UPDATE) — NO DELETE policy, NO DELETE grant (the
     lifecycle rows are immutable evidence, the P239 precedent);
   - the audit trigger (the P133 class) + `core.set_updated_at` +
     the explicit `ledgersg_app` grant + REVOKE DELETE (the §15
     master grant carries DELETE — the P239 lesson);
   - the NEW `core.release_expired_uen_claims()` SECURITY DEFINER
     function — the cross-boundary sweeper (the
     seed_default_chart_of_accounts / audit.append_event precedent:
     the lazy release must run under the app-role RLS server too,
     where an org-scoped UPDATE on ANOTHER org's claim row would
     refuse): every PENDING claim past `expires_at` flips to EXPIRED
     and its org's `uen` reservation releases (SET NULL — the
     reservation IS the org row's uen, so the UNIQUE constraint and
     the duplicate gate keep protecting by construction);
   - the census moves **43/144 → 44/147** (one table, three
     policies — the second census move of the register);
   - the one-time legacy sweep inside the rung: a DEACTIVATED org's
     UEN reservation releases (the audit's own live evidence — the
     deactivated ZZ-AUDIT-UEN-PROBE still holds 209999999Z; idempotent
     by construction: `is_active = false AND uen IS NOT NULL`).

2. **The claim-then-verify state machine.** The reservation is the
   org row's `uen` (the UNIQUE keeps holding duplicate protection —
   a live reservation blocks, a released one cannot); the claim row
   carries the lifecycle. Creating an org WITH a UEN lands a PENDING
   claim (`expires_at` = now + the window) in the SAME transaction —
   the reservation is claimed, never silently granted. The window:
   `UEN_CLAIM_WINDOW_DAYS` (settings key, default **14** — the P150
   enrolment-grace convention, the repo's own grace vocabulary).
   Unverified claims EXPIRE: the lazy sweeper materialises the expiry
   at the duplicate gate and the position read (the release is
   idempotent, cheap, and runs under both roles). VERIFIED is the
   operator's product path (below). The LEGACY bridge (the P239
   precedent): a pre-rung org (uen set, no claim row) reads
   `LEGACY` — the pre-rung holding stands (disclosed, never
   re-released by the sweeper — it has no claim row to sweep), the
   demo substrate and every existing e2e journey ride it untouched.

3. **The seams.**
   - `create_organisation`: the claim lands INSIDE the atomic block
     after the P14/C-1 `set_config` (the RLS WITH CHECK needs the
     tenant context — the seed placement doctrine); the
     create-with-UEN contract is unchanged for the caller;
   - `ensure_uen_available` (the P237 neutral gate): the lazy
     sweeper runs FIRST, then the existing check — a UEN whose claim
     expired is FREE (the legitimate entity's recovery without
     database edits), a live PENDING/VERIFIED claim and a LEGACY
     holding still refuse with the SAME neutral copy (the P237 floor
     — the oracle stays shut);
   - the deactivation view (the P194 step-up surface): the org's
     live claim RELEASES and the org's `uen` clears (LSG11-M04's
     "release the UEN on org deactivation" — a deactivated org is
     not operating; its reservation returns to the pool);
   - the PATCH uen change: the old claim RELEASES (the org
     relinquished it), the new UEN lands a fresh PENDING claim (the
     re-claim rides the same seam);
   - `get_uen_claim_position(org)` — the honest state read: the
     latest claim's status (the lazy expiry materialises first), the
     window's days remaining, the evidence, the release/transfer
     disclosures, the LEGACY/NONE shapes — member-visible via
     `GET /api/v1/{org_id}/uen-claim/` (IsOrgMember, the P210 read
     doctrine);
   - **the operator path** (the "complete ownership verification
     with the operator" the P237 copy promises — the
     mfa_unlock_totp_device convention: the operator shell IS the
     recovery channel, NO HTTP surface for the privileged actions):
     `manage.py uen_claim_admin` with `--verify` (PENDING → VERIFIED,
     evidence required, audited), `--transfer` (the audited
     dispute/transfer: the holding claim → TRANSFERRED with its org's
     uen released, the target org's claim → VERIFIED with the
     evidence, the `supersedes_claim_id` chain — verified ownership
     transfers ONLY with evidence and audit), `--release` (the
     explicit operator release), all dry-run by default with
     `--commit`, all emitting `AuditEventLog` rows
     (`UEN_CLAIM_VERIFIED` / `UEN_CLAIM_TRANSFERRED` /
     `UEN_CLAIM_RELEASED`, critical=True — the P126 doctrine: an
     unauditable privileged mutation does not happen).

4. **What stays out.** No ACRA/Corppass API integration (the
   reports' full "verify-then-reserve" future — the operator carries
   the verification until such a channel exists; the claim row
   records the evidence for audit). No frontend change rides this
   wave (the org settings card already renders the org's uen; the
   claim position surfaces via the API pair); vitest/tsc/eslint/e2e
   hold at their P239 counts. M07-deeper (the sole-filer break-glass
   record) stays REGISTERED — its own rung+ADR wave. The
   dev/demo-posture family stays IGNORED per the owner's standing
   instruction.

## The ToDo list

### Leg A — the rung (v1.2.79)

- [ ] RED: the schema rows in
  `tests/core/test_uen_claim_lifecycle_p240.py` — the table EXISTS
  with the contract columns (the status CHECK, `expires_at` NOT
  NULL, the supersedes chain FK); the RLS posture (enabled + forced +
  3 policies + NO delete grant + the §15 REVOKE); the sweeper
  function EXISTS and grants EXECUTE to the app role; the census
  tuple **(44, 147)**.
- [ ] GREEN: the §P240 block in `database_schema.sql` (CREATE TABLE
  + the sweeper function + triggers + RLS + grants + the one-time
  deactivated sweep) + the header/changelog/END-banner bump
  (v1.2.79) + `scripts/apply_p240_rung.py` (both live DBs, the
  census probe expecting 44/147).

### Leg B — the model + the service + the seams

- [ ] RED: the lifecycle rows — the claim-on-create, the position
  read (every state), the lazy expiry release, the verify gate, the
  transfer chain, the deactivation release, the PATCH re-claim, the
  legacy bridge, the P237 floor controls.
- [ ] GREEN: the `UENClaim` model (`managed=False`, the
  GSTSettlementAllocation precedent) +
  `apps/core/services/uen_claim_service.py` (claim, position,
  release, verify, transfer) + the `create_organisation` /
  deactivation / PATCH integrations + the settings key
  (`UEN_CLAIM_WINDOW_DAYS`) + `.env.example`.

### Leg C — the API surface + the operator command

- [ ] RED: the GET route row (the envelope shape, the permission
  posture); the command's honest outcomes (dry-run default, the
  typed refusals, the audit rows).
- [ ] GREEN: the position view + the URL + the serializer +
  `manage.py uen_claim_admin` (the mfa_unlock_totp_device
  convention).

### Leg D — the matrix + the corpus + the docs

- [ ] The full matrix on the remediated tree: pytest (the expected
  corpus-pin family first run — the second census move re-aims the
  43/144 + v1.2.78 pins — re-pinned in-step, then green) · vitest
  1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + the tests
  ratchet (the new module fully annotated; the new rows ride the
  shrink-only pin) · rls_smoke 17/17 · e2e:full 86/86 (the
  mobile-nav live proof rides inside) · the env sweep (the new key
  rides: 45/46/0) · the Docker health self-test (the constants
  44/147).
- [ ] The corpus bump (`scripts/bump_status_corpus_p240.py`): the
  backend count moves 4217 → 4217+N, the badge re-aims, every
  corpus-truth surface follows (AGENTS/PAD/CLAUDE headers, the
  README badge row, the API guide version ladder PREPEND, the
  poster, TESTING.md, DEPLOYMENT §7 + the §13 ladder, the Hostinger
  figures, the docker runner expect-lines, the z-summary addendum,
  the z-sandbox SKILL, the dev-sandbox SKILL).
- [ ] CHANGELOG; the screenshots on the remediated :3000/:8000 pair
  under `docs/screenshots/`; the worklog (Session 494 prepended) +
  `docs/session_494.md` + this plan.

## The acceptance evidence (the reports' own list)

Unauthenticated duplicates stay NEUTRAL (the P237 floor rows — the
oracle stays shut) · unverified claims EXPIRE (a PENDING claim past
its window releases the reservation — the legitimate entity
re-claims without database edits) · verified ownership TRANSFERS
only with evidence and audit (the transfer refuses without evidence;
the old claim TRANSFERRED with its evidence retained, the successor
VERIFIED, both audited) · deactivation RELEASES (the deactivated
org's UEN returns to the pool) · the LEGACY holding stands (a
pre-rung org never re-released by the sweeper) · the duplicate
protection PRESERVED (the UNIQUE + the neutral gate unchanged) · the
RLS smoke green under the app role (the claim lands inside the
tenant context).
