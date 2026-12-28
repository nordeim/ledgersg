# Session 652 — 2026-12-28 (P322: the review-figures dialog's bound-mirroring closure — the two un-mirrored input gates + the fourth fresh-eyes audit on NEW angles)

The session opened mid-wave (the prior context compacted after the plan
`docs/REMEDIATION_PLAN_2026-12-28_P322.md` was saved and the RED vitest
family `review-figures-bounds-p322.test.tsx` was written and measured —
RED re-confirmed this session: 5 failed + the unchanged-source control
row passed). The environment survived whole (PG 17 rootless, Redis, the
backend at :8000, next dev at :3000 — the processes from Dec 27 still
running). The register assembled by the plan's own validation pass: the
8-report family all closed, the P321 plan's §3 standing rows unchanged
(owner-side + standing watches), the live pillow check (PyPI latest
13.0.0 — the fix release STILL not shipped, L-06 stands), and the
session's own fresh-eyes audit of the P321 code on NEW angles (the
mobile-nav live DOM-verified interaction cycle, the 17-box
frontend/backend parity diff 17/17 zero drift, the query-invalidation
prefix, the stale-row status-gate probe, the two-lane hook re-read).

**Wave A (the GREEN implementation, TDD)**: the `isParseableDecimal`
helper (the exact mirror of the backend's `_validate_override_box_value`
parse+finite pair — `value.trim() !== "" &&
Number.isFinite(Number(value))`), the per-box inline error rendered under
the offending CHANGED box only (the delta-consistent semantics — an
unchanged box never rides the payload so its server-trusted value needs
no client gate), the textarea's `maxLength={500}` (the HTML hard cap)
plus the state-level cap gate (the belt-and-braces row — `fireEvent`
bypasses the HTML maxLength, the state gate defends that edge), and the
submit gate extension (`changedCount > 0 && reasonPasses && !reasonOverCap
&& !hasInvalidBox && !isPending`). The family re-measured GREEN (6/6 +
the P321 family's 4 rows re-run green — the contract unchanged on valid
paths). tsc 0, eslint 0 on the changed files.

**The LIVE full-stack UI walk (through the REAL dialog)**: the
malformed-value probe (typing "abc" into the real dialog's Box 6 → the
inline error rendered under the box + the submit stayed disabled — the
round-trip NEVER fired; the emptied-field probe the same), then the
corrected value (50.00) + the evidence reason → the submit through the
running stack — the row flipped COMPUTED → REVIEWED, the detail echoed
`box6=50.0000` + the server-derived `box8=50.0000`, the notes carried
the computed-vs-reviewed delta. The walk's throwaway row (2025-Q3 — an
older row already sitting in the dev DB, found by the full-list probe;
the create attempt answered the P179 idempotent `Created 0 return
periods` skip) stays as honest demo evidence.

**Wave B (the environmental pair)**: the hooks-tier coverage
post-change measure — **76.92 / 75.94 / 76.55 / 65.34** (the P321
posture holds exactly; the A row's gates live in the component, not
the hooks tier) vs the 79/79/79/66 pins — the environmental drift band
carried honestly, the pin NOT lowered. The e2e canonical full runner:
**86/86** (6.5m; the 88th consecutive mobile-nav no-Tailwind-v4-bug
proof riding inside). The coverage run's 1 auth-provider waitFor flake
under instrumentation re-run green (the timing band — the plain suite
1424/1424 green both before and after; the environmental class, never
a regression).

**Wave C (the deliverables)**: the corpus re-pin — the manifest
P322/session_652 (5327/1424/86/6837; backend HOLDS, vitest +6), the
CHANGELOG 3.143.0, the version cells (AGENTS/PAD 3.143.0 +
ledgersg_SKILL 2.96.0 + CLAUDE 2.206.0), the API guide 3.109.0's P322
addendum (ZERO API-visible changes — the UI-gate closure row) + the
p207 guide-head window widened 72000 → 74000 (the P215 note measured at
byte 72324 — the documented in-step convention), the poster's P322
family, the README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells + expect-lines,
the docker family (the z-summary's wave label, the z-sandbox skill's
§0.1 target — the count-moving verb "moves the target to", the
env-note's wave range, the runner's web expectation, the docker/README
totals row), the dev-sandbox skill's P322 lessons (the background-suite
death class, the coverage timing band, the idempotent-window probe, the
React date-input seam); 4 P322 screenshots PIL-verified under
docs/screenshots/ (the dialog's inline-error state among them — the
wave's own product surface); the `.env.example` zero-drift sweep
re-executed live (backend 47 reads ⊆ 48 keys, web 1 ⊆ 2).

**Gates**: pytest **5327/0/0** (the definitive close-out re-run after
the re-pin; the first run measured 5324+3 — the corpus pins detecting
the new P322 plan file against the not-yet-re-pinned poster cells, the
machinery working), vitest **1424/1424** (175 files), tsc **0**, eslint
**0**, ruff ×3 **0**, the mypy ratchets **0/0 (product) + 3428/3428
(tests)**, e2e **86/86**.
