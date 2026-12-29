# REMEDIATION PLAN 2026-12-29 P328 — the settlement link lane's duplicate-feedback residual (the P327 class's last member — the hook toast alongside the dialog's own typed-refusal alert) + the file step-up retry's silent dead end (the P327 skip's own blast radius — the two skipped codes' only feedback surface was the toast the skip removed)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed; act only on outcome/results feedback); Django 6.1 the
standing skip (the user's own instruction: focus on functionality/
code-quality/correctness/robustness via rigorous audit of the last
remediation waves); z_sandbox dev/demo warnings ignored BY DESIGN —
`https://ledgersg.jesspete.shop` / `https://ledgersg-api.jesspete.shop`
are the intentional dev/demo mirror (do not change the z_sandbox dev
env settings); `skills/` excluded from code checking, testing,
compilation.

**Register sources, all re-validated at source this session (2026-12-29)
against the P327 tree (`0b7175a9` + the owner's `c1351641`, which
carries only `docs/session_660.md` — the owner's own record of the
P327 completion; no new independent audit reports landed):**
- the eight previously digested audit reports (`2026-12-28_{1..5}` +
  `2026-12-27_{1,2,4}`) — the register re-validated: every
  category-(d) row verified CLOSED at source by P318–P327 (this
  session re-spot-checked M-3 the org PATCH unknown-field gate at
  `serializers/organisation.py:902` and M-4 the monthrange fixtures at
  `test_filed_period_ack_p134.py:147` — both in place; the P327 wave
  closed the register's own discoverability drift); the standing rows
  unchanged (C-01/C-02/C-03/H-01 owner-side per the intentional
  dev/demo mirror posture; H-02/H-03 registered for their own waves,
  tax-advice dependent; M-4/M-6 owner-side GitHub settings; L-06 the
  pillow watch re-checked live THIS session — PyPI latest stays
  13.0.0, the fix STILL not shipped; npm audit 0 re-run live);
- the P327 plan's §3 standing rows re-read — unchanged;
- this session's OWN fresh-eyes audit over the P326/P327 seams (the
  user's instruction): the same-class sweep over EVERY hook whose
  consumer renders typed codes in-dialog (the P327 find's own
  follow-through — the pay/review/amend/banking lanes audited clean:
  their dialogs carry no typed-code surface, the hook toast is the
  only feedback; the F7/declare-final/register/make-payment alert
  surfaces are zod field errors, not server codes) — TWO new finds
  (§1 A and §1 B), both in the same duplicate-feedback/blast-radius
  doctrine family as the P327 closure;
- the mobile-nav live probe re-run on the running stack: **17/17**
  (`scripts/mobile-nav-audit.js` — the compiled v4-safe
  `transitionProperty: "transform, translate, visibility"` shape, no
  Tailwind-v4 bug);
- the environment: the full-survival shape (PG + both databases + the
  v1.2.106 rung ledger + Redis + the venv + node_modules + both dev
  servers + the substrate all survived the recycle; the baseline
  matrix measured on the untouched tree — the P327 manifest counts
  expected to reproduce exactly).

## §1 the validated register

### A (MEDIUM — this session's fresh-eyes find 1: the settlement link lane's duplicate feedback — the P327 class's remaining member)

Validated at source: `useLinkCashEvidence`'s hook-level `onError`
toasts "Link refused" for EVERY `ApiError` — but the SettlementDialog's
own surface renders the SAME typed refusals in-dialog: the
callsite (`reports-client.tsx` `linkCash.mutate` →
`setLinkErrorCode(error instanceof ApiError ? error.code : null)`)
feeds the dialog's `REFUSAL_COPY[linkErrorCode] ?? "The link was
refused — check the evidence and retry."` `role="alert"` — the five
mapped codes (`cash_evidence_already_linked`,
`cash_evidence_org_mismatch`, `cash_evidence_currency_mismatch`,
`cash_evidence_one_only`, `allocation_reversed`) AND the fallback for
any other non-null code. On the real round trip both TanStack callbacks
fire: the hook's toast ALONGSIDE the dialog's inline alert — the exact
duplicate-feedback class the P175/P177/P327 doctrine polices, on the
one lane the P327 sweep did not reach (the dialog-level tests pin only
the in-dialog rendering — `settlement-dialog.test.tsx` r4b renders the
code directly; the hook-level rows are the missing pin).

**Fix (the P327 convention, the null-code boundary honored):**
- `useLinkCashEvidence`'s `onError`: an `ApiError` WITH a non-null
  `code` returns without toasting (the dialog renders — the mapped copy
  or the fallback — so the dialog IS the feedback);
- a code-less `ApiError` (an untyped 4xx/5xx — `code?: string` is
  optional in the `ApiError` class) and a transport fault keep their
  toasts (the dialog renders NOTHING for them — the toast is the only
  feedback; the P176 blast-radius lesson: enumerate every consumer of a
  removed surface before removing it);
- RED-first hook rows: the mapped-code refusal → no "Link refused"
  toast; an unmapped-but-typed code → no toast (the fallback renders);
  the code-less ApiError control → the toast STAYS; the transport-error
  control → the "Link failed" toast STAYS.

### B (MEDIUM — this session's fresh-eyes find 2: the file step-up retry's silent dead end — the P327 skip's own blast radius)

Validated at source: the P327 skip removed the hook-level toast for
`residual_input_tax_unacknowledged` and `reviewer_filer_same` on the
grounds that "the in-dialog surface IS the feedback" — but the
STEP-UP RETRY path consumed that toast as its own only feedback:
- the backend's gate ordering (`return_service.file_return`): the
  step-up gate (`require_step_up`, line ~2280) fires BEFORE the
  segregation gate (`reviewer_filer_same`, line ~2533) — so on an
  MFA-enabled filer the first submit answers the typed 403
  `mfa_step_up_required` WITHOUT the segregation gate ever running;
- the frontend then captures the pending payload, CLOSES the filing
  dialog (it yields to the prompt), and opens the StepUpPrompt;
- the verified retry (`handleFilingStepUpVerified`) re-fires the
  mutation — and NOW the downstream gates run for the first time:
  a reviewer==filer org answers the typed 400 `reviewer_filer_same`
  at the RETRY, where:
  - the dialog is closed (its in-dialog segregation disclosure cannot
    render — it was the P327 skip's stated feedback surface),
  - the retry callsite's `onError` handles ONLY
    `mfa_step_up_required`,
  - the hook-level `onError` now SKIPS the code (the P327 change) —
    **no feedback surface fires at all**: the filer verifies the MFA
    code and nothing happens (the silent dead end the P175/P176
    blast-radius doctrine exists to prevent — "when removing a
    feedback surface, enumerate every consumer of that surface and
    give each either the new surface or an explicit branch"; the
    P327 wave enumerated the dialog's consumer but missed the retry
    path's).
- the residual code itself cannot hit at the retry (the P326 captured
  payload carries the flag — the P175 full-payload doctrine), but the
  segregation code genuinely can (the reviewer==filer state is stable
  across both attempts; it simply never got evaluated before the MFA
  gate).

**Fix (the P176 blast-radius doctrine — the retry path gets its own
explicit branch):**
- `handleFilingStepUpVerified`'s `onError` gains the explicit branch:
  the two P327-skipped codes toast the refusal's own message at the
  CALLSITE (the retry path's feedback lane — `toast` imported from
  `@/hooks/use-toast`, the same module every hook uses), while every
  other non-MFA error keeps the hook's generic toast (the unchanged
  consumer);
- RED-first component rows (the P326 test family's mock-capture
  idiom): the first mutate rejects `mfa_step_up_required` → the
  prompt's `onVerified` captured → the retry rejects
  `reviewer_filer_same` → a toast with the refusal's message MUST fire
  (currently silent → RED); the residual-code twin of the same row.

### The standing riders

The corpus re-pin (the manifest P328/session_661 — backend HOLDS at
5386 [the wave is web-tier only; the P303 "holds" grammar], vitest
+the A/B rows); the CHANGELOG 3.149.0 + the version cells (AGENTS/PAD
3.149.0, ledgersg_SKILL 2.102.0, CLAUDE 2.212.0) + the API guide
3.115.0's P328 addendum (no API-visible change — both closures are
web-tier feedback routing) + the poster's P328 family; the 4 P328
screenshots under `docs/screenshots/`; the `.env.example` zero-drift
sweep; the DEPLOYMENT lane (no new applier — no schema rung this
wave); the docker/ z-sandbox family's wave-label refresh; the
dev-sandbox skill's P328 lessons; the worklog + this plan's own
closure; the commit + the SSH-wrapper push to main.

## §2 Execution order

1. **Wave A (the settlement link skip)** — RED hook rows first (the
   mapped-code, the unmapped-code, and the two controls), then the
   `useLinkCashEvidence` onError skip.
2. **Wave B (the retry's explicit branch)** — RED component rows (the
   StepUpPrompt mock-capture idiom over the P326 family's substrate),
   then the `handleFilingStepUpVerified` branch + the toast import.
3. **The gates** — the full pytest definitive run (the canonical bare
   invocation, the PATH/psql knob carried), the vitest full suite
   (FOREGROUND), tsc + eslint, ruff ×3, the mypy ratchets, the e2e
   full runner (the 94th consecutive mobile-nav proof riding inside),
   the populated-upgrade drill (PARITY), the `env_example_sweep.py`
   zero-drift run, `npm audit`.
4. **The riders** — the screenshots, the docs (the API guide's
   addendum + the poster's P328 family + the README/AGENTS/CLAUDE/PAD
   count cells + the docker-family wave labels + the dev-sandbox
   skill's lessons), the worklog entry, the CHANGELOG row, the
   manifest, the session_661 log, the commit, the SSH-wrapper push.

## §3 Standing rows (unchanged)

- z-mirror 镜像重建 — owner-side; act only on feedback.
- Django 6.1 — the standing skip (the user's instruction).
- C-01/C-02/C-03/H-01 — owner-side/deployment-side (the intentionally
  dev/demo mirror posture per the user's instruction; the git-history
  credential incident + the restore runbook rehearsal are owner-side
  containment actions).
- H-02/H-03 (InvoiceNow transaction-date seam + the mandate cohort/
  exclusion taxonomy) — registered for their own waves (tax-advice
  dependent).
- M-6 (branch protection) — owner-side (GitHub settings).
- L-06 pillow (CVE-2026-137940) — the fix release still not shipped
  (PyPI latest stays 13.0.0, re-verified this session); upgrade when
  13.1.0 ships.
- The hooks-tier coverage pin — never lowered.
- L-5 (demo-password claim) — rejected as not-reproducing at P324;
  unchanged.
