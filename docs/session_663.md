# Session 663 — P329 (2026-12-29)

**The wave**: the step-up retry's enrolment lane — the P328 Wave B
closure's own missing third code. Both reports-page step-up retry
handlers left the enrolment code unhandled while their hooks skip it;
a retry meeting the typed 403 `mfa_enrolment_required` had no feedback
surface at all. One fresh-eyes find, one class, closed RED-first.

## The environment (the second consecutive full-survival shape)

PG + both databases (rung v1.2.106, census 48/158) + Redis + the venv +
node_modules + both dev servers + the substrate all survived the
recycle. `git pull` brought the owner's `f01e4157` (carries only
`docs/session_662.md` — the owner's record of the P328 completion; no
new audit reports, no code changes). The readiness probes alone
sufficed.

## The register

The prior eight audit reports' register re-validated against the
P328 tree. The standing rows unchanged: C-01/C-02/C-03/H-01
owner-side (the intentional dev/demo mirror posture); H-02/H-03
registered for their own waves (tax-advice dependent); M-4/M-6
owner-side; L-06 the pillow watch (PyPI latest stays 13.0.0 —
re-checked live); npm audit 0.

## The find (MEDIUM)

The P176 doctrine applied to the P328 Wave B closure's own
completeness: the retry handlers' code coverage enumerated against
each hook's skip list. `handleFilingStepUpVerified` (the P328 closure)
handles the MFA re-prompt + the two P327-skipped codes but NOT
`mfa_enrolment_required`; `handlePayStepUpVerified` handles only the
MFA re-prompt — while `useFileGSTReturn` and `usePayGSTReturn` both
SKIP the enrolment code at hook level (the P177 row: "the panel IS
the feedback"). At the RETRY the EnrolmentRequiredPanel does NOT
render (`setEnrolmentRequired` is set only by the first-submit dialog
branches, which never run on the retry path) — the filer/payer
verified their MFA code and nothing happened. The banking retry
handlers carry the branch already (receive-payment-form.tsx:221-228 —
its own comment names the doctrine: "every retry path handles the
typed refusals it can meet"); the reports page is the lane the
doctrine never reached.

Closed RED-first: two mock-capture rows drove the full cycle (first
submit → step-up refusal → verify click → retry → enrolment refusal →
the `mfa-enrolment-required` panel asserted) — measured RED on both
handlers (the silent dead end confirmed), then both retry handlers
gained the branch: `setEnrolmentRequired(true)` (the persistent panel
renders) + the captured pending payload clears. GREEN.

## The gates

- pytest **5386/0/0** (the attempt-measure honestly recorded: the
  untouched-tree baseline 5379+7 — six corpus-pin rows correctly
  detecting the P328→P329 re-pin mid-run + one genuine re-pin miss
  [the docker README totals row, the single-line shape a
  newline-targeted replace missed], each fixed in-step; the corpus
  pin sweep 86/86 green; the definitive re-run green);
- vitest **1469/1469 (180 files)** (+2 the enrolment-retry rows);
- tsc **0** · eslint **0** · ruff ×3 **0** · the mypy ratchets
  **0/0 + 3428/3428**;
- e2e **86/86** — the 95th consecutive mobile-nav no-Tailwind-v4-bug
  proof riding inside;
- the populated-upgrade drill **PARITY (exit 0)**;
- rls_smoke **17/17** as `ledgersg_app`;
- the `.env.example` sweep **zero drift** (backend 47 ⊆ 48, web 1 ⊆ 2);
- `npm audit` **0**.

## The corpus re-pin

The manifest P329/session_663 — 5386 (HOLDS — web-tier-only wave)/
1469/86/6941. CHANGELOG 3.150.0; the version cells 3.150.0 (AGENTS/PAD)
+ ledgersg_SKILL 2.103.0 + CLAUDE 2.213.0 + the API guide 3.116.0's
P329 addendum (no API-visible change; the p207 window HOLDS at 90000 —
the P215 note at 86051, the P214 note at 86894) + the poster's P329
family + every count surface (README, AGENTS, CLAUDE, PAD, DEPLOYMENT,
TESTING, the dev-sandbox skill, the hostinger skill, the docker
family) + 4 P329 screenshots PIL-verified, MD5-distinct under
`docs/screenshots/`.

## The standing rows (unchanged)

z-mirror 镜像重建 owner-side; Django 6.1 the standing skip; C-01…
H-01 owner-side; H-02/H-03 registered for their own waves; M-6
owner-side; L-06 pillow (13.0.0 stays latest); the hooks-tier coverage
pin never lowered; L-5 rejected.
