# REMEDIATION PLAN 2026-12-29 P329 — the step-up retry's enrolment lane (the P176 pattern doctrine the banking forms already document — "every retry path handles the typed refusals it can meet" — applied to the reports page's two retry handlers the P328 closure left one code short)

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
against the P328 tree (`3ab80448` + the owner's `f01e4157`, which
carries only `docs/session_662.md` — the owner's own record of the
P328 completion; no new independent audit reports landed):**
- the eight previously digested audit reports' register re-validated
  (every category-(d) row CLOSED at source by P318–P328; the standing
  rows unchanged — C-01/C-02/C-03/H-01 owner-side, H-02/H-03
  registered for their own waves, M-4/M-6 owner-side, L-06 the pillow
  watch re-checked live — PyPI latest stays 13.0.0);
- the P328 plan's §3 standing rows re-read — unchanged;
- this session's OWN fresh-eyes audit over the P327/P328 changes (the
  user's instruction; the P176 doctrine: the previous sprint's diff is
  the next sprint's audit input) — the P328 Wave B closure's own
  completeness walk: the retry handlers' code coverage enumerated
  against each hook's skip list (the blast radius of the P175/P177
  hook-level skips at the RETRY path, where the first-submit dialog
  branches do not run) — the banking retry handlers each carry the
  enrolment branch (`receive-payment-form.tsx:224` — its own comment:
  "every retry path handles the typed refusals it can meet", the
  pattern doctrine) while the reports page's two retry handlers do
  not: `handleFilingStepUpVerified` (P328 Wave B added the two P327
  codes but NOT the enrolment code) and `handlePayStepUpVerified`
  (only the MFA re-prompt) — ONE new find (§1 A);
- the mobile-nav live probe re-run on the running stack: **17/17**
  (the compiled v4-safe `transitionProperty: "transform, translate,
  visibility"` shape, no Tailwind-v4 bug);
- the environment: the full-survival shape again (PG + both databases
  + the v1.2.106 rung ledger + Redis + the venv + node_modules + both
  dev servers + the substrate all survived; `git pull` + the readiness
  probes sufficed).

## §1 the validated register

### A (MEDIUM — this session's fresh-eyes find: the step-up retry's enrolment lane — the P328 Wave B closure's own missing third code)

Validated at source: the two reports-page step-up retry handlers leave
the enrolment code unhandled while their hooks skip it:

- `handleFilingStepUpVerified` (the P328 Wave B closure) handles the
  MFA re-prompt + the two P327-skipped codes (`residual_input_tax_
  unacknowledged`, `reviewer_filer_same`) — but NOT
  `mfa_enrolment_required`, which `useFileGSTReturn`'s hook-level
  `onError` SKIPS (the P177 row: "the enrolment flavour renders the
  persistent EnrolmentRequiredPanel — the panel IS the feedback");
- `handlePayStepUpVerified` handles only the MFA re-prompt — and
  `usePayGSTReturn`'s hook-level `onError` SKIPS
  `mfa_enrolment_required` too (the same P177 row);

At the RETRY the enrolment panel does NOT render — `setEnrolmentRequired(true)`
is set only by the FIRST-submit dialog branches (the filing dialog's
and the pay dialog's own `mfa_enrolment_required` arms), which do not
run on the retry path — so a retry meeting the typed 403
`mfa_enrolment_required` has NO feedback surface at all: the callsite
branch does not exist, the hook toast is skipped, the panel state is
never set. The filer/payer verifies their MFA code and nothing happens
— the exact silent-dead-end class the P328 Wave B closed for the two
P327 codes, one code short.

The banking forms carry the branch already (`receive-payment-form.
tsx:221-228` — the acknowledge retry's own enrolment arm, its comment
naming the doctrine: "every retry path handles the typed refusals it
can meet (the P176 pattern doctrine)") — the reports page is the
lane the doctrine never reached.

**Fix (the P176 pattern doctrine, the banking shape carried to the
reports page's two retry handlers):**
- `handleFilingStepUpVerified`'s `onError` gains the
  `mfa_enrolment_required` branch: `setEnrolmentRequired(true)` (the
  persistent EnrolmentRequiredPanel renders — the enrolment-window
  story + the manager-rescue remedy) + `setFilingStepUpPending(null)`
  (the captured payload clears — a later verify never re-files it);
- `handlePayStepUpVerified`'s `onError` gains the same branch:
  `setEnrolmentRequired(true)` + `setPayStepUpPending(null)`;
- RED-first vitest rows (the P328 mock-capture family's own idiom,
  one file): the filing retry driven full-cycle (first submit →
  `mfa_step_up_required` → the prompt's verify click → the retry →
  the `mfa_enrolment_required` refusal → the
  `data-testid="mfa-enrolment-required"` panel MUST render —
  currently nothing renders → RED) + the pay retry's twin row (the
  PaymentDialog submit driven through the same cycle).

### The standing riders

The corpus re-pin (the manifest P329/session_663 — backend HOLDS at
5386 [the wave is web-tier only; the P303 "HOLDS" grammar], vitest
+2 the enrolment-retry rows); the CHANGELOG 3.150.0 + the version
cells (AGENTS/PAD 3.150.0, ledgersg_SKILL 2.103.0, CLAUDE 2.213.0) +
the API guide 3.116.0's P329 addendum (no API-visible change — the
closure is web-tier feedback routing) + the poster's P329 family; the
4 P329 screenshots under `docs/screenshots/`; the `.env.example`
zero-drift sweep; the DEPLOYMENT lane (no new applier — no schema rung
this wave); the docker/ z-sandbox family's wave-label refresh; the
dev-sandbox skill's P329 lessons; the worklog + this plan's own
closure; the commit + the SSH-wrapper push to main.

## §2 Execution order

1. **Wave A (the two retry branches)** — RED rows first (the filing
   retry + the pay retry rows, both driving the full cycle), then the
   two `mfa_enrolment_required` branches.
2. **The gates** — the full pytest definitive run (the canonical bare
   invocation, the PATH/psql knob carried), the vitest full suite
   (FOREGROUND), tsc + eslint, ruff ×3, the mypy ratchets, the e2e
   full runner (the 95th consecutive mobile-nav proof riding inside),
   the populated-upgrade drill (PARITY), the `env_example_sweep.py`
   zero-drift run, `npm audit`.
3. **The riders** — the screenshots, the docs (the API guide's
   addendum + the poster's P329 family + the README/AGENTS/CLAUDE/PAD
   count cells + the docker-family wave labels + the dev-sandbox
   skill's lessons), the worklog entry, the CHANGELOG row, the
   manifest, the session_663 log, the commit, the SSH-wrapper push.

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
