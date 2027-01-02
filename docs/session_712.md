GSTA-03's mechanics confirmed at HEAD (the 1-Apr-only guard, the `apportioned_input_tax`-as-claimed derivation, no 8.6 arm). The registered rows remaining without baselines: GSTA-03 (Medium), GSTA-06, GSTA-07. Following the established pattern, land the **GSTA-03 baseline** — it's the natural next (the delegated audit's evidence is detailed; its fix spans the De Minimis Box-7 treatment + the LPA generalisation). Verify the De Minimis compute site and the p156 LPA tests:
All three GSTA-03 mechanics verified at HEAD. Writing the P353 plan:
B1 — the freeze-pin gate:
The docstring string differs — check the actual wording:
The phrase wraps across two lines ("never an\nauto-claim"). Fix the pin:
That edit is clumsy (a dead assertIn hack). Clean it properly:
The first edit left an orphaned message block. Remove it:
The intended shape (3 freeze pins green, the baseline row red). B2 — the baseline document:
All green (4/4 + the regression families 39 passed; ruff 0; ratchet 3425). Launch the full suite:
The corpus re-pin while the suite runs — manifest (6127 → 6131, badge 7788 → 7792):
The surfaces sweep (one pass):
CHANGELOG 3.174.0, then boot the stack for screenshots:
Write the session log and worklog while the stack boots:
Screenshots **7/7**. Stop the servers, wait for the suite:
**6127/4/1 of 6131** — the count lands exactly (+4). Verify the four and run the battery:
The exact standing four; **corpus battery 138/138 GREEN — one pass** (the third consecutive). Finalize, commit, push:
Prose false-positives only; committed as `dd9329a9`. The push:
**Pushed and verified: `refs/heads/main @ dd9329a == local HEAD`.** Post-push scan and the notification:
Email delivered (HTTP 200). Record the wave lessons:
The tree is clean; everything is pushed and verified. The wave is complete.

## P353 — complete, committed, and pushed

**Push.** Commit `dd9329a9` on `main` (no new branch), pushed through `docs/ssh_git_wrapper_v3.py`: `remote verified: refs/heads/main @ dd9329a == local HEAD` — independently confirmed via `ls-remote`. The deploy key and shim are shredded/removed; the pushed diff carries zero key material (the 7 tree hits are the pre-existing wrapper/skill detection strings, none touched). The completion summary was emailed to your AgentMail inbox (HTTP 200).

**The wave — the GSTA-03 ruling baseline.** The facts-for-ruling ladder continues (P348 MFAA-05 → P349 GSTA-01 → P352 GSTA-02 → P353 GSTA-03). The register's remaining Medium statutory row now has its landed evidence base — [GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md):

- **The verified mechanics** — the De Minimis flag is disclosure-only (the computed Box 7 grows by the apportioned residual only, never the guide's Appendix-3 full claim); the LPA surface serves only the Apr-Jun quarter of the calendar-quarter cycle (the 1 May/1 Jun tax-year filers **and** monthly filers have no LPA surface today); the annual claimed sum is override-blind; the para-8.6(a) arm is absent; and the serializer's `"provisional"` is a constant, not a state.
- **The concrete figures** — computed **9,708.25** vs the guide's **10,112.76** in a satisfied quarter: an under-claim (no penalty exposure, recoverable) that also flows into the GL.
- **The options with tradeoffs** — recommendation **(a)+(c) together**: the full-claim quarter and the LPA true-up are one statutory design; landing either alone widens a divergence. **The ruling stays the tax owner's.**
- **The freeze gate** (`test_gsta03_ruling_freeze_p353.py`, 4 rows) pins the pending state — the ruling, when made, is a deliberate in-step change, never drift.

**Gates.** Backend **6127/4/1 of 6131** — the count lands exactly (+4); the four are the exact standing set. The corpus battery **138/138 GREEN — the third consecutive one-pass**. Vitest 195/1565 with the coverage ratchet green; tsc/eslint 0; mypy 3425/3425; ruff clean. The standing loop on the mirror: zero-filing **20/20**, browser probe **8/8**, live harness **46/1/47** (the one failure the registered F-05 row), mobile nav **12/12** — no Tailwind v4 bug, the sixteenth consecutive sprint. Screenshots **7/7** under `docs/screenshots/*-p353*`. Corpus re-pinned **6131 / 1565 / 96 / 7792**; CHANGELOG 3.174.0; schema v1.2.109 holds.

**Registered (owner rulings — baselines landed for MFAA-05, GSTA-01, GSTA-02, GSTA-03):** GSTA-06/07; F-04/GSTA-04/05/08; F-05 mirror-side; MFAA-08/10/11; F-06…F-12 (+ the z-sandbox env's two MFA keys for your rebuild checklist); the v1.2.110 family; M-01b; a live Docker boot.

Key documents: [REMEDIATION_PLAN_2027-01-02_P353.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/REMEDIATION_PLAN_2027-01-02_P353.md) · [GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md) · [session_711.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/session_711.md) · [worklog.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/worklog.md).
