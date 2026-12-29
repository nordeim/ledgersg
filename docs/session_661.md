# Session 661 — P328 (2026-12-29)

**The wave**: the settlement link lane's duplicate-feedback closure (the
P327 class's one remaining member) + the file step-up retry's silent
dead end (the P327 skip's own blast radius) — both fresh-eyes finds over
the P326/P327 seams, both the duplicate-feedback/blast-radius doctrine
family.

## The environment (the full-survival shape)

The sandbox survived between sessions with EVERY layer intact — PG (the
postmaster + both databases + the v1.2.106 rung ledger), Redis (PONG),
the venv, node_modules, both dev servers, and the demo substrate. The
readiness probes alone sufficed (pg_isready → redis PING → the demo
login 200 → web 307): `git pull` brought the owner's `c1351641`
(carries only `docs/session_660.md` — the owner's record of the P327
completion; no new audit reports, no code changes).

The baseline matrix on the untouched tree: the mobile-nav live probe
**17/17** first (`scripts/mobile-nav-audit.js` — the compiled v4-safe
`transitionProperty: "transform, translate, visibility"` shape, no
Tailwind-v4 bug), then the full pytest baseline — which measured
**5383+3**: the three failures are the poster's plan-link pin rows
correctly detecting the new `docs/REMEDIATION_PLAN_2026-12-29_P328.md`
file saved into docs/ while the baseline ran (the P321 corpus-pin
first-run signature — the machinery working, not a regression).

## The register

The prior eight audit reports' register re-validated against the P327
tree — with the M-3 (the org PATCH unknown-field gate at
`serializers/organisation.py:902`) and M-4 (the monthrange fixtures at
`test_filed_period_ack_p134.py:147`) closures spot-verified at source.
The standing rows unchanged: C-01/C-02/C-03/H-01 owner-side (the
intentional dev/demo mirror posture); H-02/H-03 registered for their
own waves (tax-advice dependent); M-4/M-6 owner-side; L-06 the pillow
watch (PyPI latest stays 13.0.0 — re-checked live); npm audit 0.

## A — the settlement link lane's duplicate feedback (MEDIUM)

`useLinkCashEvidence`'s hook-level `onError` toasted "Link refused" for
every `ApiError` while the SettlementDialog renders the SAME typed
refusals in-dialog: the callsite feeds `linkErrorCode` for every
ApiError, and the dialog renders `REFUSAL_COPY[code]` for the five
mapped link codes (`cash_evidence_already_linked`,
`cash_evidence_org_mismatch`, `cash_evidence_currency_mismatch`,
`cash_evidence_one_only`, `allocation_reversed`) plus the fallback line
for any other non-null code. On the real round trip both TanStack
callbacks fired — the toast ALONGSIDE the in-dialog `role="alert"`.

Closed RED-first: the two rows (the mapped code + an unmapped-but-typed
code) measured RED; the skip landed (an ApiError WITH a non-null code
returns without toasting — the dialog IS the feedback); the two
controls pinned the kept surfaces (a code-less ApiError keeps
"Link refused" — the dialog renders nothing for it; a transport fault
keeps "Link failed"). GREEN 4/4.

## B — the file step-up retry's silent dead end (MEDIUM)

The P327 skip's own blast radius: the backend's gate ordering in
`file_return` runs the step-up gate (~line 2280) BEFORE the
segregation gate (~line 2533) — so on an MFA-enabled filer the first
submit answers `mfa_step_up_required` without the segregation gate
ever running. The verified retry then runs the downstream gates for
the FIRST time, with the filing dialog CLOSED (it yielded to the
prompt): a `reviewer_filer_same` refusal at the retry had NO feedback
surface at all — the retry callsite handled only the MFA code, and the
P327 hook-level skip had removed the toast the retry consumed as its
only feedback. The filer verified the MFA code and nothing happened.

Closed RED-first: two StepUpPrompt mock-capture rows drove the full
cycle (first refusal → the prompt → verify → the retry → the
segregation/residual refusal → the toast asserted) — measured RED
(silent), then `handleFilingStepUpVerified`'s `onError` gained the
explicit branch: the two skipped codes toast the refusal's own message
at the CALLSITE (the retry path's own feedback lane; the `toast` import
joins the client). GREEN.

## The gates

- pytest **5386/0/0** (the attempt-measures honestly recorded: the
  untouched-tree baseline 5383+3 [the poster plan-link pins — the
  corpus machinery detecting the new plan file]; the first post-change
  run 5382+4 [the p178 totals-row parenthetical, the p233 CHANGELOG
  claim outrunning the file cell, the p234 "holds the target at" verb
  form — the exact P320 lesson — and the p225 README frontend row;
  each a re-pin-shape miss on my own first pass, each fixed in-step];
  the definitive re-run green);
- vitest **1467/1467 (179 files)** (+6 the P328 rows);
- tsc **0** · eslint **0** · ruff ×3 **0** · the mypy ratchets
  **0/0 + 3428/3428**;
- e2e **86/86** — the 94th consecutive mobile-nav no-Tailwind-v4-bug
  proof riding inside;
- the populated-upgrade drill **PARITY (exit 0)**;
- rls_smoke **17/17** as `ledgersg_app`;
- the `.env.example` sweep **zero drift** (backend 47 ⊆ 48, web 1 ⊆ 2);
- `npm audit` **0**.

## The corpus re-pin

The manifest P328/session_661 — 5386 (HOLDS — the wave is web-tier
only)/1467/86/6939. CHANGELOG 3.149.0; the version cells 3.149.0
(AGENTS/PAD) + ledgersg_SKILL 2.102.0 + CLAUDE 2.212.0 + the API
guide 3.115.0's P328 addendum (no API-visible change; the p207 window
widened 87000 → 90000 — the P215 note at 85175, the P214 note at
86018) + the poster's P328 family + every count surface (README,
AGENTS, CLAUDE, PAD, DEPLOYMENT, TESTING, the dev-sandbox skill, the
hostinger skill, the docker family) + 4 P328 screenshots PIL-verified
under `docs/screenshots/`.

## The standing rows (unchanged)

z-mirror 镜像重建 owner-side; Django 6.1 the standing skip; C-01…
H-01 owner-side; H-02/H-03 registered for their own waves; M-6
owner-side; L-06 pillow (13.0.0 stays latest); the hooks-tier coverage
pin never lowered; L-5 rejected.
