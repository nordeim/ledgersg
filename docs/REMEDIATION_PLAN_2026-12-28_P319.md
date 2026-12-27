# REMEDIATION PLAN 2026-12-28 P319 — the P318 register's outstanding rows + this session's own re-validation

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (the mirror env
commits landed with the owner's own log_16; no new mirror feedback this
session — no action); Django 6.1 the standing skip (the user's own
instruction: focus on functionality/code-quality/correctness via rigorous
audit of the last remediation waves); z_sandbox dev/demo warnings ignored
by design (the intentional dev/demo mirror posture — do not change the
z_sandbox dev env settings); `skills/` excluded from code checking,
testing, compilation.

**Register sources, all validated at source this session (2026-12-28)
against the P318 tree (`f9cac835`):**
- the 4 independent audit reports `2026-12-27_{1,2,3,4}` re-validated
  row-by-row against the CURRENT tree (post-P318) — every P318 fix
  re-verified in place (the F7 supersession reversal, the three PROTECT
  mirrors, the override_divergence disclosure, the 1.2.102/1.2.104 seed
  rows, the vitest deterministic mock, the portability trio);
- the 5 prior reports `2026-12-26_{1,2,3,5}` carried by the 4 new
  reports' own reconciliations (same consensus rows);
- the P318 plan's own §3 registered next-wave rows (the segregation
  product shape + the parity-drill negative-probe battery);
- this session's own fresh-sandbox rebuild: the baseline suite measured
  5255/51F first (all 51 = the `ledgersg_app` dev-parity password gap in
  the fresh cluster — environmental, closed by the documented
  `ALTER ROLE ... PASSWORD 'CHANGE_ME_IN_PRODUCTION'` convention) and the
  definitive re-run green (see the worklog's Session 646 record).

**The P318 fixes this session re-verified at source (the baseline
established):** A the supersession block's reversal call +
`supersession_reversal` disclosure (return_service.py:2850-2914); B the
`PROTECT` mirrors (threshold_snapshot.py:88, journal_entry.py:30,
bank_transaction.py:23-29); C the `override_divergence` block
(return_service.py:2544-2602); D the fresh-boot seed chain
(core.schema_rung_history rows 1.2.100-1.2.104 verified live in the
fresh-loaded dev DB); E the providers-index deterministic mock; F the
portability trio (`PGBIN_PSQL` precedence, the guaranteed-empty tempdir
`p318-pathless-`, the TEST_PG_PORT pop).

## §1 the validated register (validated at source this session)

**A (HIGH product-shape — r3's M-01, the P318-registered "full
segregation" row).** The P318 Wave C landed the honest DISCLOSURE lane
(`override_divergence` on the filed declaration) and registered the
full product shape for this wave. The gap: `file_return`'s override
branch still lets the filer FILE figures the reviewer never saw: r3's
exhibit (reviewer saw Box 6 90.00; filer filed 0.00) still files today,
only now with the divergence stamped on the declaration. The reviewer's
certification is not binding on the filed figures. Validated at source:
the P108 review gate (`return_service.py:2310-2320`) already forces
every boxes-filing through REVIEWED — but the review certifies the
ROW's figures while the filer's boxes may diverge from them at file
time (the manual-only boxes 9-12/15-21 included: row value 0.0000 at
review, the filer's value at filing — the reviewer never saw it).
**Fix (Wave A, TDD — the r3 three-leg shape, this session's own
product decision on the P318-registered open question):**
(1) **store overrides before review**: `review_return` gains the
optional `boxes` payload — the REVIEWER supplies the FINAL figures
(the manual sections and any corrected computed box) under the review
transaction (the same allow-list + Decimal parse + Box-13 negative
gate + derived-identity recompute the file-time lane carries; the
review stamps then certify THOSE values — the second person attests
the figures that will file); the HTTP view/serializer gain the payload
(additive surface — a plain review stays a plain review);
(2) **the file-time refusal**: `file_return` with `boxes` on a
reviewed row REFUSES any value diverging from the row's now-reviewed
figures — the typed `reviewed_boxes_divergent` error names the
remedy (route the corrections through the review seam, or
force-recompute the corrected books and review again); the
identical-value boxes stay fileable (the operator's confirmation
no-op — the API surface keeps its shape);
(3) the re-review loop already exists (the force-recompute regresses
REVIEWED→COMPUTED and clears the stamps per P158/L-04) — the refusal
message names it.
**Tests:** the new `test_segregation_refusal_p319.py` family (a1 the
RED exhibit: REVIEWED + divergent boxes → the typed refusal; a2 the
review-with-figures lane: the reviewer supplies the revised figures at
review, the filing (confirming or plain) succeeds with the figures the
reviewer saw; a3 the identical-boxes no-op files; a4 the
force-recompute re-review loop; a5 the plain no-override filing
control) + the corpus families that file with boxes on REVIEWED rows
re-routed through the review seam (the figures move from the file call
to the review call — ~15 files, mechanical) + the P318 disclosure
family's divergent lane rewritten to the new posture (the exhibit now
REFUSES; the confirming lane and the plain control hold).

**B (MEDIUM — r1's M-01 + r2's M-01 + r4's M-01, the P318-registered
"negative-probe battery" row).** `scripts/populated_upgrade_parity.py`
docstring/CI text advertise "the app-role negative probes: the upgraded
volume refuses the app-role DSN as the fresh volume does" — the
implementation carries NO app-role probe (only the superuser RESTRICT
refusal probe at 3b), and the comparison loop diffs 4 dimensions
(tables/columns/policies/constraints) while `schema_parity_check.py`
owns 11. Green CI can be over-read as full migration/app-role
equivalence; function/grant/trigger/RLS-flag drift stays invisible.
**Fix (Wave B, TDD):** (1) the app-role negative probe battery lands in
the drill: an `ledgersg_app` DSN probe against BOTH the upgraded
scratch AND the fresh volume asserting the SAME fail-closed posture on
each (RLS: a no-context app-role session reads ZERO tenant rows on both
volumes — the posture survived the upgrade); (2) the comparison loop
gains the earlier family's dimensions (indexes, triggers, function
bodies + search_paths, RLS flags (relrowsecurity/relforcerowsecurity),
views, sequences); (3) the drill's own test re-pins (the
`test_populated_upgrade_drill_p313.py` family's expected-output rows
carry the new probe names + dimensions).
**Tests:** the drill's RED-first local execution (PARITY exit 0 with
the new probes) + the updated p313 family pinning the drill's own
source text (the advertised probes now exist).

**C (MEDIUM — r3's M-02, validated at source).**
`compute_apportionment` returns `(None, 0.00)` when total supplies ≤ 0
(fail-closed — no basis, nothing claimable). r3's live exhibit: a
period whose only transaction was the RS imported service — output
tax 36.00, Box 7 = 0, `residual_input_tax` 36.00, `recovery_rate`
null, `warnings` **empty** — the residual input tax is silently
dropped with no operator prompt (r3: "do not treat 'no basis' as 0%
recovery without saying so").
**Fix (Wave C, TDD — the disclosure lane, the house pattern):**
`get_warnings` gains the no-basis warning when
`residual_input_tax > 0` and `apportionment_rate is None`: the period
has NO supplies (no attribution basis), the residual input tax was NOT
apportioned, and the operator must decide (e.g. the longer-period rate
via the box override with workings — the same remedy lane the De
Minimis/reg-33 warnings already name). The compute-time log warning
joins the Box-13/legacy-fallback pattern.
**Tests:** a new `test_zero_basis_apportionment_p319.py` family (a1 the
RC-only period carries the warning on the serializer's warnings list +
the compute log; a2 the mixed-period control carries no such warning;
a3 the zero-residual period with no supplies carries no warning).

**D (MEDIUM — r3's M-03, validated at source this session: zero
callers in apps/web/src for `request-f7`/`extend-f7-deadline`/
`declare-final`/`retained-assets`).** The backend surfaces all exist
(views + serializers + URLs); the F7 proposal VIEW exists in the UI
(f7-proposal-dialog.tsx) — but the operator cannot REQUEST an F7 from
the UI (only via the API), cannot extend an F7 deadline, and an F8
user cannot manage the retained-asset schedule or declare final (the
F8 filing refuses without the declarations —
`retained_asset_boxes_incomplete`). r3: "a user can amend a filed
return in the UI but cannot then request the F7 there."
**Fix (Wave D, TDD):** the frontend flows land:
- `use-reports.ts`: the `endpoints.gst()` seams gain the four URL
  builders (`returnRequestF7`, `returnExtendF7Deadline`,
  `returnRetainedAssets`, `returnDeclareFinal`) + the hooks
  (`useRequestF7`, `useExtendF7Deadline`, `useRetainedAssets`
  list/create/delete, `useDeclareFinal`) — the sibling family's own
  toast/invalidate pattern;
- `reports-client.tsx`: the FILED row's action group gains "Request F7"
  (a reason dialog — the evidence trail, ≥1 char); the F7 row gains
  "Extend deadline" (new_deadline + reason); the F8 row gains the
  retained-assets schedule + "Declare final" (the three explicit
  declarations cross-checked by the service);
- new dialogs: `request-f7-dialog.tsx`, `f7-deadline-dialog.tsx`,
  `retained-assets-dialog.tsx`, `declare-final-dialog.tsx` — the
  sibling dialogs' own shapes.
**Tests:** vitest — the hooks' mock-api tests + the dialogs' render
tests (the sibling `__tests__` families' own pattern); the reports
family's existing tests stay green (the row-action additions are
additive).

**E (LOW — the hardening batch, all validated at source):**
- **E1 (r4's L-03, the `tv` bool edge):** `authentication.py`'s
  `int(tv)` accepts a JSON `true`/`false` (bool is an int subclass —
  `int(True)` = 1) — a signed token with `tv: true` reads as version 1.
  The guard: `isinstance(tv, bool)` → the typed
  `access_revoked` refusal before `int()`. A hardening row (exploitable
  only with the signing key — C-01 stays owner-side).
- **E2 (r3's I-03, the F8 9% literal):** the F8 deemed-tax computation
  hard-codes `Decimal("0.09")` (return_service.py:1526 — the
  qualifying retained-asset OMV's output tax). The fix: the rate is
  DERIVED from the SR tax code in force at the return's tax point
  (`TaxCodeService.get_tax_code_by_code(org, "SR", as_of=period_end)`
  — the seeded rate history 0.07/0.08/0.09 exists; the lookup falls
  back to the literal only when no code is in force, disclosed in the
  test).
- **E3 (r3's L-02, the axe rows):** the organisation switcher's
  `aria-label="Switch organisation"` does not CONTAIN its visible text
  (the org name) — WCAG 2.5.3 label-content-name-mismatch (axe
  "serious"); the same class on a Settings button; a heading-order
  violation. Fixed by containing the visible text in the accessible
  name + the heading-level correction — pinned by this session's own
  live axe run (the verification phase's browser pass).
- **E4 (r3's L-07 — validated NO-ACTION this session):** the rung
  scripts' `_resolve_psql` chains (PG_BIN → the sandbox path → PATH)
  already carry the portability contract; the hardcoded `/home/z/...`
  literal is the chain's own fallback, not a defect. Carried in the
  record.
- **E5 (r3's L-06, the pillow CVE — the standing dependency row):**
  CVE-2026-137940 (`pillow 13.0.0` via WeasyPrint); no fixed release
  shipped upstream at this session's check; the exposure is Reasoned
  (no app use of `ImageMath`). Registered as the standing dependency
  watch (upgrade when 13.1.0 ships) — no action this wave.

**F (the corpus re-pin + the deliverables).** The manifest P319 +
session_646; CHANGELOG 3.140.0; the version cells (AGENTS/PAD
3.140.0 + ledgersg_SKILL 2.93.0 + CLAUDE 2.203.0 + the API guide's
new-endpoint rows); the poster's P319 family; the README/AGENTS/
CLAUDE/PAD/DEPLOYMENT count cells; the API_CLI_Usage_Guide's refusal +
warning + UI-flow rows; 4 P319 screenshots (PIL-verified) under
docs/screenshots/; the `.env.example` zero-drift sweep; the mobile-nav
live check (the 85th consecutive no-Tailwind-v4-bug proof); worklog +
session_646; the commit + the push via the SSH wrapper.

## §2 Execution order (TDD, RED→GREEN)

1. **Wave A** — the segregation refusal lane + the re-review loop (A)
   + `test_segregation_refusal_p319.py` + the P318 family's c1
   rewrite.
2. **Wave B** — the parity-drill app-role battery + the dimension
   breadth (B) + the p313 family re-pin.
3. **Wave C** — the zero-basis apportionment warning (C) +
   `test_zero_basis_apportionment_p319.py`.
4. **Wave D** — the F7/F8 UI flows (D): the endpoints + hooks + the
   four dialogs + the row actions + the vitest families.
5. **Wave E** — the hardening batch (E1 the tv guard + its test; E2
   the SR-rate derivation + its test; E3 the axe fixes).
6. **Wave F** — the full gates (pytest definitive + vitest + tsc +
   eslint + ruff + mypy ratchets + the mobile-nav probe + the e2e
   baseline) + the corpus re-pin + the screenshots + the
   `.env.example` sweep + worklog + session_646 + commit + push.

## §3 Standing rows (unchanged)

z-mirror (owner-side — act only on the owner's feedback), Django 6.1
(the standing skip), the C-01/C-02/C-03/H-01/H-02/H-03 owner-side
production blockers (the intentional dev/demo mirror posture — the
key-custody/history/runbook/InvoiceNow-cohort families), M-04
(branch protection — owner-side GitHub settings), r3's M-05 (same),
L-02's demo-tenant hygiene (the live mirror's own data — owner-side),
L-03's Cloudflare beacon (deployment-side), L-06 pillow (the
dependency watch), the `.env.example` zero-drift sweep at cutoff.
