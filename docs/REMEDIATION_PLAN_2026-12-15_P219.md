# REMEDIATION PLAN — P219 — 2026-12-15 (session 443)

## The retained-asset integrity-truth wave — the four 2026-12-15 audit reports (`docs/Independent_Code_Review_Audit_Report_2026-12-15_{1..4}.md`) re-validated a third time against the P218 remediated tree (`207fddc5`, pushed; the smoke matrix green on it: the corpus gates + the P217/P218 standing gates 29/29 · ruff 0 · the mobile-nav family 17/17 live — the seventh consecutive live proof, NO TailwindCSS v4 bug), their one remaining actionable code-level residual closed TDD-first + the standing gate that pins it

The head: this session's directive (the owner's 2026-12-15 continuation
instruction, the session-442 prompt) re-validated the four reports
against the P218 tree at `1d352a91` (the P218 commit + the owner's own
session-442 log preservation; the code tree byte-identical to the
pushed P218 state). The third-order validation verdict:

- **The dev/demo posture family stays IGNORED per the owner's standing
  instruction** — no dev-env change, same as P217/P218.
- **The P216-registered redesign family stays REGISTERED** (F7
  supersession/expiry, the payment-allocation reconciliation, the F8
  public-creation route, the IGDS evidence model, the UEN entity-claim
  workflow) — each a schema rung + its own ADR + a dedicated wave.
- **P218's two residuals verified closed** (the registry-equality pin +
  the unlock atomicity — the standing gate green inside the smoke).
- **The class sweeps (this session's own second-order pass):**
  - The **P126 criticality family** — CLEAN. Every privileged-mutation
    emission (the membership mutations, the factor changes, the P218
    operator unlock) rides `critical=True`; the remaining non-critical
    sites are observability rows (the P126 doctrine's own fail-open
    contract for non-privileged rows: login/logout, bank-account CRUD,
    Peppol acks).
  - The **P206/LSG-L04 IntegrityError-narrowing family** — one genuine
    residual: `gst/services/return_service.py:2658` (the F8
    retained-asset declaration) catches broad `IntegrityError` and
    unconditionally returns the duplicate-description refusal
    (`retained_asset_duplicate`). Every sibling catch was narrowed in
    the earlier waves (the organisation create/update to
    `organisation_uen_key`; the period-create to the UNIQUE race +
    the GST-P201 trigger mapping; webauthn/MFA to their named
    challenge/enrolment conflicts) — this sibling never was. An
    unrelated CHECK/FK violation on the retained-asset INSERT would
    wear the misleading "already on the schedule … rename the entry"
    remedy and lose its actual category — exactly the LSG-L04 class
    the four reports name, surviving in the F8 declaration seam.

**The fix (one row, the standing house style — fail-closed, additive,
no schema rung; v1.2.65 holds, the census holds at 42/141):** the catch
narrows to the named violation alone — `SQLSTATE 23505` AND the
`uq_retained_asset_description` constraint (the DDL's own
`UNIQUE(return_id, description)`, the ORM Meta's mirrored name). Every
other integrity violation re-raises through the honest typed refusal
(`retained_asset_refused` with the constraint's own text in details) —
the truth-telling contract the P206 precedent set for the period-create
sibling. NO behaviour change for the duplicate-desc happy path (the
named constraint still maps to the typed duplicate refusal); the change
is strictly the error-category truth for the non-duplicate violations.

## Leg A — the RED-first gate (the module that fails on the P218 tree)

`tests/gst/test_retained_asset_integrity_truth_p219.py` — 6 rows:

1. **The duplicate-description contract (2 rows):** the named violation
   (a second row with the same description on the same F8) answers the
   typed `retained_asset_duplicate` refusal whose message carries the
   description — the standing contract, pinned. (GREEN before and
   after — the control rows.)
2. **The truth rows (2 rows):** a NON-unique `IntegrityError` raised
   by the INSERT (a CHECK-class violation — simulated by patching
   `RetainedAsset.objects.create` to raise a `IntegrityError` carrying
   a non-23505 sqlstate) surfaces the honest
   `retained_asset_refused` 500-free refusal carrying the violation's
   own text — NOT the misleading duplicate remedy. (RED on the P218
   tree: today every violation maps to the duplicate refusal.)
3. **The source-level pin (1 row):** the catch site consults the
   sqlstate + the constraint name (`uq_retained_asset_description`) —
   the source-level contract (the P218 gate's own inspect-style pin,
   the house convention for one-row seams).
4. **The narrowing invariant (1 row):** a 23505 violation whose
   constraint is NOT `uq_retained_asset_description` (a different
   unique constraint racing on the same table) ALSO refuses honestly —
   the sqlstate ALONE is never sufficient (the belt-and-braces row).

RED expectation on the P218 tree: rows 2 (×2) + 3 + 4 FAIL (the broad
catch maps everything to the duplicate refusal; no sqlstate consult);
the 2 duplicate-contract controls PASS.

## Leg B — the one code-seam edit

`apps/gst/services/return_service.py:2658` — the catch narrows:

```python
except IntegrityError as exc:
    if _is_retained_asset_duplicate(exc):
        raise ValidationError(...retained_asset_duplicate...) from exc
    raise ValidationError(
        f"The retained-asset declaration was refused by the database: "
        f"{_violation_text(exc)}",
        code="retained_asset_refused",
    ) from exc
```

with `_is_retained_asset_duplicate` the sqlstate+constraint-name filter
(the organisation seam's own `_integrity_error_is_uen_unique` shape, the
P217 precedent) and `_violation_text` the diagnostic-safe constraint
text extraction (the existing `str(cause)` family the P206 mapping
already uses).

## Leg C — the fallout forecast

The retained-asset family's existing tests
(`test_retained_asset_*`, the F8 declaration rows in the gst suite):
the duplicate-desc rows are the controls (unchanged); no test mints a
non-unique IntegrityError on this seam (verified by grep — the family
exercises the typed refusals and the duplicate key alone) — expected
ZERO fallout. Verified by the gst-suite re-run.

## Leg D — the verification + docs batch

The full matrix re-run (pytest [3816 + the gate's 6] · vitest 1314 ·
e2e:full 86) · the corpus bump `scripts/bump_status_corpus_p219.py`
(the manifest + the surfaces: backend **3816 → 3822**, badge **5216 →
5222**) · CHANGELOG **3.99.52** · the API guide **3.99.26** register
row (the F8 retained-asset error-category note) · `docs/session_443.md`
· the worklog entry · the sandbox SKILL's P219 notes · the canonical
screenshot set (the 8 standing surfaces) · the commit + the wrapper
push.

## The open decisions (this session's own calls, made and recorded)

1. **The honest refusal is a 400-class `ValidationError`, not a
   re-raise** — the P206 precedent: the caller's contract is the
   typed refusal (the 400 with the violation's text in details), never
   the raw 500. A CHECK/FK violation is a client-category error (the
   value shape the API guide documents), and the typed envelope
   preserves the fail-closed posture (the mutation rolled back — the
   atomic block's own rollback).
2. **The constraint-name check is belt-and-braces beside the sqlstate**
   — the sqlstate alone (23505) would map ANY unique race on the table
   to the duplicate remedy; the constraint name pins the remedy to the
   named violation. The L04 lesson from the organisation seam applied
   verbatim.
3. **No schema rung** — the fix is service-layer only; the DDL's own
   constraint (UNIQUE(return_id, description)) is untouched; v1.2.65
   holds, the census holds at 42/141.
4. **The P126 family needs NO wave** — the sweep verdict is CLEAN
   (every privileged mutation critical; the observability rows
   deliberately fail-open per the doctrine). Recorded here so the next
   session does not re-derive it.

## The standing register after this wave

The P216 register (F7, the payment reconciliation, the F8 public route,
the IGDS evidence, the UEN entity-claim) + the LSG-L02 schema-side
EXECUTE-hygiene row (held for its own schema rung alongside the F7
family) remain the forward queue. Everything else the four
2026-12-15 reports name is now closed (P217's five + P218's two + this
row) or deliberately ignored (the dev/demo posture family per the
owner's standing instruction). **This is the LAST actionable
code-level residual the four 2026-12-15 reports carry** — the next
wave's material is the P216 register's schema rungs.

---

## The execution record (session 443 — the plan validated, then executed)

Executed as written, with one discovery the plan's Leg B did not
forecast: the ORM-migration's live constraint name
(`retained_asset_return_id_description_key`) differs from the
canonical DDL's (`uq_retained_asset_description`) — the live probe (a
real duplicate insert inside the pytest harness) surfaced it, and the
narrowing filter accepts the NAME PAIR (the org seam's own `("",
"organisation_uen_key")` precedent shape). The RED-first gate measured
**4 RED / 1 control** on the P218 tree (the two truth rows, the
source-level pin, the helper-contract row RED; the duplicate-contract
control green); after the one code-seam edit the gate reads **5/5
GREEN**. The fallout: ZERO — the retained-asset family's existing rows
are the controls (the named duplicate key; green before and after);
the gst suite's 3 staleness/serialization teardown flakes are
pre-existing (stash-verified on the untouched tree; the full battery
is the arbiter). The final matrix: pytest **3822/3822** · vitest
1314/1314 · e2e 86/86 · ruff 0 · the corpus bump (backend 3816 →
3822, badge 5216 → 5222) · NO schema rung — v1.2.65 holds, the census
holds at 42/141. Leg D's artifacts (the canonical screenshot set, the
docs batch, the wrapper push) executed in full.
