# REMEDIATION PLAN — P218 — 2026-12-15 (session 441)

## The step-up scope-stamping + unlock-audit-atomicity wave — the four 2026-12-15 audit reports (`docs/Independent_Code_Review_Audit_Report_2026-12-15_{1..4}.md`) re-validated against the P217 remediated tree (`56c4a9f2`, pushed; the full matrix green on it: pytest 3807/3807 · vitest 1314/1314 · e2e:full 86/86 · the mobile-nav family 13/13 live — the sixth consecutive live proof, NO TailwindCSS v4 bug; ruff 0 · mypy product 0/0 · the corpus gates green), their two remaining actionable code-level residuals closed TDD-first + the standing gate that pins them

The head: this session's directive (the owner's 2026-12-15 continuation
instruction, the session-440 prompt) re-validated the four reports against
the P217 tree at `176bfd58` (the P217 commit + the owner's own session-440
log preservation). The validation verdict:

- **The dev/demo posture family stays IGNORED per the owner's standing
  instruction** — the z_sandbox dev environment and its demo credentials
  are the intentional testing/demo deployment; no dev-env change this
  wave, same as P217.
- **The P216-registered redesign family stays REGISTERED** (F7
  supersession/expiry, the payment-allocation reconciliation, the F8
  public-creation route, the IGDS evidence model, the UEN entity-claim
  workflow) — each a schema rung + its own ADR + a dedicated wave.
- **P217 closed the five first-order residuals** (the summary AR/AP
  split, the journal guard's opening-capital path, the constraint-name
  mapping, the CN-against-DRAFT refusal, the gst_dereg_date settings
  surface) — this session's second-order pass re-verified every one of
  their seams green before auditing (the standing gate 16/16 inside the
  29-row smoke).
- **Two actionable code-level residuals remain** (both `Verified at
  source`, both carried by ≥2 of the four reports — LSG-L01 is carried by
  report 4 + report 1's LSG7-L01 twin; LSG-L03 is report 4's own + the
  report 3 audit-lab family):

1. **LSG-L01 (the step-up scope-stamping gap)** —
   `core/services/mfa_service.py:965`: `STEP_UP_STAMPED_SCOPES` holds
   only `{filing, role_grants}`; the other ten registered scopes accept
   ANY fresh same-session window (the coverage rule at line 1063: a
   window covers its own scope plus every NON-stamped scope). The
   sensitive ten — `mfa_deactivate` (the TOTP disarm), `passkey_removal`,
   `org_deactivation`, `gst_payment`, `gst_amend`, `gst_registration`,
   `gst_settings`, `bank_details`, `payments`, `exports` — are each
   single-window-cross-reachable: one ordinary ceremony (say `exports`)
   opens the disarm, the passkey removal, the org deactivation and the
   GST payment within the TTL. The reports' own test matrix (report 3's
   §7.4: "T07 → signature mismatch" family) rides the same seam.
   **Fix:** stamp every scope in the registry — `STEP_UP_STAMPED_SCOPES`
   becomes the full twelve (the registry minus nothing; the `session`
   ceremony scope is not a gate). The one-line coverage rule inverts to
   "a window covers ONLY its own stamped scope" — every scope now
   demands a window opened for itself. An unstamped (NULL-scope) window
   covers nothing (the pre-change rows re-step-up — fail-closed,
   additive, the same P202 doctrine extended to the whole registry).
   This is a BEHAVIOURAL tightening: one ceremony per sensitive
   operation, which is exactly the audit's recommendation ("Stamp every
   scope, at minimum disarm/removal/deactivation/payment").

2. **LSG-L03 (the operator-unlock audit atomicity gap)** —
   `core/management/commands/mfa_unlock_totp_device.py:142-176`: the
   device reset (`TotpDeviceModel.objects.filter(pk=...).update(...)`)
   commits OUTSIDE any transaction wrapping the audit row, and the
   `AuditEventLog.emit` call rides the default fail-open path
   (`critical=False`) — a real unlock can commit while its audit row
   dies (the P126 doctrine's own words: "a privileged mutation and its
   audit row are ATOMIC"; the unlock is precisely a privileged
   mutation). **Fix:** wrap the reset + the emit in ONE
   `transaction.atomic()` block and pass `critical=True` — the
   audit-writer failure then rolls the unlock back (the row lands or
   nothing happens).

**The doctrine:** both rows are the standing house style — fail-closed,
additive, no schema rung (v1.2.65 holds, the census holds at 42/141), no
API envelope change (the typed `MfaStepUpRequired` 403's shape is
unchanged; only its frequency for cross-scope windows changes — which is
the fix), no dev-env change.

## Leg A — the RED-first gate (the module that fails on the P217 tree)

`tests/security/test_step_up_stamping_unlock_audit_p218.py` — 14 rows:

1. **The stamping matrix (11 rows):** for each of the ten sensitive
   scopes + the two already-stamped: a window stamped for scope X
   satisfies X (green), a window stamped for X REFUSES scope Y (the
   typed `MfaStepUpRequired`), and a NULL-scope (unstamped) window
   refuses every scope. RED on the P217 tree for the ten (they pass
   cross-scope today); GREEN after the one-line inversion.
2. **The live-call-site contract (2 rows):** the eleven production call
   sites' scope strings are each registered AND stamped — pinned by
   asserting `STEP_UP_STAMPED_SCOPES == STEP_UP_SCOPES` (the registry
   equality pin: any future scope joins BOTH frozensets or the gate
   fails — drift can never silently ungat a seam).
3. **The unlock-atomicity pair (4 rows):** (a) the unlock + the audit
   row land together on the happy path; (b) an audit-writer failure
   (patched to raise) rolls the UNLOCK back (the device stays locked —
   `critical=True` + the atomic block); (c) the emit call carries
   `critical=True` (the source-level pin); (d) the command's dry-run
   default stays dry (no unlock, no audit row).

RED expectation on the P217 tree: the 10 cross-scope rows FAIL (the
bug), the 2 registry-equality rows FAIL, the atomicity 3 FAIL (the
emit is fail-open + unatomic), the dry-run control row PASSES.

## Leg B — the two code-seam edits

1. `apps/core/services/mfa_service.py` —
   `STEP_UP_STAMPED_SCOPES: frozenset[str] = frozenset({ ... the full
   twelve ... })` (the registry's own members) + the coverage comment
   updated (the P202 doctrine note inverted to the full-registry form).
   The rule at line 1063 itself NEEDS NO CHANGE —
   `stamp_scope == scope or scope not in STEP_UP_STAMPED_SCOPES`
   already refuses cross-scope when every scope is stamped (the second
   disjunct goes vacuously false). One constant, one comment — the
   smallest possible diff.
2. `apps/core/management/commands/mfa_unlock_totp_device.py` — the
   reset + the emit wrapped in `with transaction.atomic():`; the emit
   gains `critical=True`; the docstring's own atomicity note added.

## Leg C — the fallout forecast (the existing tests the change moves)

- The step-up tests that mint a window for one scope and then exercise
  another (`test_step_up_policy_p194.py`, `test_webauthn_p139.py`'s
  exports family, the P202 pair's own tests) — each re-aimed by minting
  the window FOR the scope under test (the ceremony helper's scope
  argument), never by un-stamping.
- The unlock command's own tests (the p186-era operator-unlock family)
  — green (the happy path is unchanged; only the failure path
  tightens).
- The e2e family: the F5 filing + amend flows already re-step-up per
  scope (the specs mint per-scope windows) — expected UNMOVED; verified
  by the e2e:full re-run.

## Leg D — the verification + docs batch

The full matrix re-run (pytest [3807 + the gate's 14 + the fallout
delta] · vitest 1314 · e2e:full 86) · the corpus bump
`scripts/bump_status_corpus_p218.py` (the manifest + the twelve
surfaces + the poster tile/prov/meta) · CHANGELOG **3.99.51** · the API
guide **3.99.25** register row (the behavioural note: a step-up window
now covers only its own scope — every sensitive seam re-ceremonies;
the unlock's audit atomicity) · `docs/session_441.md` · the worklog
entry · the sandbox SKILL's P218 notes · the canonical screenshot set
(the 8 standing surfaces) · the commit + the wrapper push.

## The open decisions (this session's own calls, made and recorded)

1. **Stamp the FULL registry, not the audit's minimum four** — the
   audit's "at minimum" list is disarm/removal/deactivation/payment;
   the house doctrine (the P202 comment's own words: "the crown
   jewels") names the whole registry as sensitive-by-construction;
   a half-stamped registry leaves the same class open between the
   lesser scopes (gst_amend ↔ gst_settings is exactly the cross-walk
   the reports demonstrate). The full-registry stamp is also the
   SIMPLER pin: registry equality, one constant.
2. **The NULL-scope window covers NOTHING** — the P202 doctrine
   extended to the whole registry (an unstamped window is no window;
   the re-login is the remedy). This is fail-closed and matches the
   existing behaviour for the stamped pair exactly.
3. **The unlock's criticality rides the P126 contract** — the
   `critical=True` path already exists (the membership mutations use
   it); the unlock joins it (the operator's reset IS a privileged
   mutation — the audit's own reasoning).
4. **No API-envelope change** — the 403's `details.scope` field already
   discloses the demanded scope; the client's per-scope ceremony
   (the MfaStepUpRequired handler) already renders per-scope prompts.
   The change is invisible to the envelope; only cross-scope reuse
   dies.

## The standing register after this wave

The P216 register (F7, the payment reconciliation, the F8 route, the
IGDS evidence, the UEN entity-claim) + the LSG-L02 family (the MFA
policy resolver's argument binding — the schema-side EXECUTE hygiene
row, held for its own schema rung alongside the F7 family) remain the
forward queue. Everything else the four 2026-12-15 reports name is
either closed (P217's five + these two) or deliberately ignored (the
dev/demo posture family per the owner's standing instruction).

---

## The execution record (session 441 — the plan validated, then executed)

Executed as written. The RED-first gate measured **5 RED / 4 control**
on the P217 tree (the registry-equality pin, the cross-scope matrix ×2,
the unlock-rollback row, the critical-pin row RED; the ceremony-stamp,
the foreign-sid, the happy-path unlock, the dry-run control rows
green); after Leg B the gate reads **9/9 GREEN**. The fallout held
exactly the Leg C forecast's class, one file wider than named: p136 /
p146 / p184 / p190 / p194 / p139's ceremony helpers now thread their
own seam's scope, and p202's two shared-model rows are re-aimed at the
refusal direction (the shared model RETIRED — the re-aimed rows pin it).
The final matrix: pytest **3816/3816** · vitest 1314/1314 · e2e 86/86 ·
ruff 0 · the corpus bump (backend 3807 → 3816, badge 5207 → 5216) ·
NO schema rung — v1.2.65 holds, the census holds at 42/141. Leg D's
artifacts (the canonical screenshot set, the docs batch, the wrapper
push) executed in full.
