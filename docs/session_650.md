# Session 650 — 2026-12-28 (P321: the review-figures UI closure — the P319 capability's own web lane + the third fresh-eyes audit on NEW angles)

The session opened on the freshly-pulled tree (`1f93497c` — P320's
`22d4d227` + the owner's session-649 completion log; no new independent
audit reports, no mirror feedback). The environment survived whole (PG
17 rootless, Redis, the backend at :8000, next dev at :3000 — the
processes from Dec 27 still running). The register assembled: the
8-report family all closed (re-verified by P320's row-by-row pass), the
P320 plan's §3 standing rows unchanged (owner-side + standing watches),
the live pillow check (PyPI latest 13.0.0 — the fix release STILL not
shipped, L-06 stands), and this session's own fresh-eyes audit on NEW
angles (the lock-ordering sweep, the e2e specs' assertion honesty, the
P318/P319 test families' honesty, the vitest mock class, the
endpoint-coverage sweep — the angles P320's checklist did not carry).

**The find (the register's A row — the r3-M-03 class on the P319 seam
itself)**: the P319 review-figures capability (the REVIEWER certifies
the FINAL figures at the review transition) was API-only —
`useReviewGSTReturn` (the P10 wiring, pre-P319) posted `{}`, while the
UI's own statutory surfaces (the reg-34 note + the LPA hint) instructed
operators to "the reviewed box-override path" the web app could not
perform. The baselines first (vitest 1412/1412, tsc 0, eslint 0, ruff ×3
0, the mypy ratchets 0/0 + 3428/3428; the first pytest baseline measured
5324+3 — ALL three the corpus pin family correctly detecting the new
P321 plan file against the not-yet-re-pinned poster cells — the
machinery working, not a regression).

**Wave A (TDD RED-first)**: the 2-family vitest run measured RED (the
dialog's import failure + the hook's payload lane), then the
implementation: the `ReviewFiguresDialog` (the 17 OVERRIDABLE boxes
pre-filled with the row's current values from the detail — the derived
4/8/18/20 never render, the server re-derives them; the
changed-boxes-only delta payload; the ≥10-char evidence-reason gate; the
keyed inner-component + useState-initialiser shape the ESLint
react-hooks/set-state-in-effect gate demanded — the first shape used an
effect and the rule fired, the split component is the family-consistent
fix) + the two-lane `useReviewGSTReturn` (the plain string lane
byte-identical — the P10 one-click callers unchanged; the payload lane
carries `{boxes, override_reason}`) + the "Certify figures" row action
on COMPUTED rows. The families GREEN (6 rows: the dialog's
pre-fill/gates/delta-payload/cancel + the hook's two lanes); the full
suite 1418/1418 (174 files) — zero regressions.

**Wave A (the LIVE full-stack UI walk — the P320 LIVE-WALK lesson
class, now through the REAL dialog)**: a throwaway quiet-quarter return
(2026-Q3, older than the demo org's 2029 period ladder) computed via
the API, then the walk drove the RUNNING UI — the agent-browser session
logged in, the reports GST tab's row carried both "Review" and "Certify
figures", the dialog's 17 fields pre-filled (all zeros — the quiet
quarter), the certified Box 6 (50.00) + the evidence reason submitted
through the real stack: the row flipped COMPUTED → REVIEWED, the toast
"Figures certified" fired, the detail echoed `box6=50.0000` + the
server-derived `box8=50.0000` (the non-IGDS 18/20 pair correctly
blanked — the P201 doctrine), the notes carried the computed-vs-reviewed
delta. The negative probe: a deliberately divergent file-time tender
(box6=40) answered the typed `reviewed_boxes_divergent` refusal (HTTP
400, the review-seam remedy named). The plain filing filed EXACTLY what
the reviewer saw (FILED, `box6=50.0000`). The drill row's FILED
permanence: the DB trigger refused the delete (the statutory record),
the retention floor is period_end + 5 years DERIVED by
`trg_return_retention_floor` (never writable — an UPDATE reports
UPDATE 1 and the BEFORE trigger silently restores the derived value, so
the authorised purge inventory stays empty) — the row stays as honest
demo evidence (the e2e's own throwaway-period doctrine; a P321 lesson
pinned in the dev-sandbox skill).

**Wave B**: the hooks-tier coverage pair — pre 76.06/75.36/75.72/61.7,
post 76.92/75.94/76.55/65.34 (the A row's two-lane hook tests moved
every metric up; still below the 79/79/79/66 pins — the environmental
drift band, the pin NOT lowered, the drift carried honestly). The
canonical e2e full runner: **86/86 in 6.3m** — the 87th consecutive
mobile-nav no-Tailwind-v4-bug proof riding inside (375×812, all 8 links,
aria correct — the nav-open shot DOM-verified during the screenshot
phase).

**The screenshots (4, PIL-verified)**: the Certify-figures dialog (the
wave's own product surface — the certified Box 6 + the reason typed +
the enabled submit), the GST desktop (the Q3 FILED row carrying the
walk's evidence), the dashboard desktop, the mobile nav open at
375×812. The screenshot substrate reverted after (the throwaway Q2
COMPUTED row + its audit rows deleted — the pre-filing lifecycle is the
app's own).

**The corpus re-pin (the count-moving wave — vitest 1412 → 1418,
badge 6825 → 6831)**: the manifest P321/session_650; CHANGELOG 3.142.0;
the version cells 3.142.0 (AGENTS/PAD) + ledgersg_SKILL 2.95.0 + CLAUDE
2.205.0; the API guide 3.108.0 (the P321 addendum — ZERO API-visible
changes, the UI-reachability closure row); the poster's P321 family
(the wave label, the census note, the prov line's sprint, the plan
links, the sprint tile, the register line, the foot-prov, the
stat-note's counts, the badge cell); the README/AGENTS/PAD/CLAUDE count
cells + expect-lines (the badge 6831, the frontend rows 1418, the Key
Metrics rows, the Test Breakdown tables, the npm-test lines, the
DEPLOYMENT expect-lines for both suites); the docker family (the
z-summary's wave label, the z-sandbox skill's §0.1 target — the
count-moving verb form "moves the target to" per the P303 grammar, the
env-note's wave range); the hostinger figures + the summand label; the
dev-sandbox skill's P321 lessons (the drill-row FILED-permanence
posture + the retention-floor seam, the agent-browser viewport seam, the
corpus-pin first-run shape, the ESLint set-state-in-effect gate's
keyed-component fix). The corpus pin families green after the re-pin
(92/92 over the p84/p159×3/p161/p178/p213/p214/p225/p228/p233/
p234×2/p235×2 selection — two honest operator-class finds en route:
the "target MOVES to" verb order breaking the p234 regex [the P303
grammar is "moves the target to", the object form], and a line-wrap
breaking the literal phrase; both fixed and re-verified green beside
their neighbors). The `.env.example` zero-drift sweep re-executed live
at cutoff (backend 47 config() reads ⊆ 48 template keys, web 1 ⊆ 2 —
SWEEP OK).

**The definitive close-out suite**: the baseline measured 5324+3
(the corpus pins detecting the new plan file — the machinery working);
the first definitive attempt measured 5323+4 — four further unpinned
count surfaces the initial re-pin pass missed (the z-sandbox runner's
web expectation, the docker/README totals row, the poster's
meta-description badge count, and the p207 guide-head window — the
P321 version entry pushed the historical P215 note past the 70000-byte
window; widened 70000→72000 per the test's own documented in-step
convention). All four re-pinned + the families re-verified green (23
rows); the definitive re-run measured 5327/0/0 — the close-out gate
re-established on the fully re-pinned tree.

The worklog carries the full session-650 record; the commit + the push
via the SSH wrapper to `main` close the wave. Standing registers
unchanged: z-mirror (owner-side — no feedback this session), Django
6.1 (the standing skip), the owner-side production blockers, L-06
pillow (the dependency watch — the fix verified not shipped at PyPI).
