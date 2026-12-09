我将开始 P152 修复周期。先建立任务清单，然后从刷新工作区开始。
`session_315.md` is the user's record of my P152 work — no new directive. This is **session 316 / P153** (canonical screenshots 1632-1639 + sprint 1640 per the formula). Starting the baselines + reading the register:
The register's candidates are read. The P153 lane decision: **M-04 (the F7 assistance view) as the feature lane + M-06 (the corpus gauge) as the rider** — M-01/M-03 (the auth pair) stay forward. Validating M-04 at source:
The seam is mapped. Checking the F7's compute path + the web's F7 surface:
The returns panel is mapped — the F7 rows flow through the generic table. Checking the baselines, then writing the plan:
All baselines exact (2672 / 1035 / 17-17 / translate — verdict #112: no TailwindCSS v4 bug). Writing the P153 plan:
The P153 plan is saved. Leg A RED — the box keys + the existing F7 test pattern:
The fixture pattern is clear. The compute method's name + the file path's gate:
Writing the Leg A RED suite:
RED proof (5/6 — the sixth is the regression guard, trivially green). The GREEN — checking the helpers:
All mapped (the compute covers box1-8/13/14; the rest are operator-supplied). Writing the GREEN patch:
A live find: the API guide documents `request-f7` but the view/URL never landed — the unrouted-seam class. Leg A lands both routes. The file view's pattern:
The same guard false-positive (the URL skip) + a double-inserted service method. Fixing both:
Two test-shape fixes (the 4dp canonical form + the column-default zeros):
**Leg A backend GREEN (6/6).** The churn census:
Backend 2678, zero churn. The Leg A web half — the returns hooks + the api-client:
Writing the Leg A web RED suite:
RED proof. The GREEN — the generate hook's export + the api-client's gst block:
All mapped. The GREEN (the dialog + the hook + the URL + the wiring):
The dialog suite 4/4. The wiring in the reports client:
**Leg A complete (tsc OK, reports suites 37/37).** Leg B — the corpus reader + the health shape:
The pattern is mapped (the P134 precedent). The boot-guard family's home:
The check pattern is mapped. Writing the Leg B RED suite:
RED proof (the missing vocabulary). The Leg B GREEN:
Clean. The boot check (step 3):
The P122 fixture pattern. Rewriting my two boot-check tests:
**Leg B GREEN (7/7).** The full rounds:
The P152 panel's unescaped apostrophe. Fixing:
**All gates green: backend 2685 · vitest 1039 · tsc/eslint/ruff 0 · mypy 702/823.** Restarting the backends + the e2e:
The health block is live (the off-state visible — exactly M-06's ask) + rls_smoke 13/13. The e2e + the capture script:
The F7 minted via the live route. Fixing the stale reference:
1640 captured. The docs batch (while the e2e runs):
The comma form again (the README's Test Suites intro):
**The corpus gate 4/4 (badge 3810).** The session record + the worklog while the e2e finishes:
**E2E:FULL 86/86** (exit 0, first run). The canonical captures:
The session is complete — all commits pushed to `main` and the remote verified at `c307919a`. Here is the final report.

## What this session (316 / P153) did

Your `8b6876a8` commit carried `docs/session_315.md` (the record of my session-314/P152 work — no new directive), so this session followed the standing cycle. The baselines reproduced exactly (pytest 2672, vitest 1035, mobile-nav 17/17 — verdict #112: no TailwindCSS v4 bug, translate PASS), then the register's top two lanes ran as P153 — **M-04** (the F7 assistance view) + **M-06** (the breach-corpus gauge). NO schema rung: a read-only proposal + a JSONB declaration key + a health surface.

**1. Leg A — the F7 assistance view (M-04):** `propose_f7_figures` — a DRAFT F7's source FILED figures sided against the LIVE subledger compute, per box, with the deltas (the operator-supplied class — Boxes 9-12, 15-17, 19, 21 — carries `null` proposed, never invented), via the new `GET /gst/returns/{id}/f7-proposal/`. The refusal-to-invent doctrine UNCHANGED (the proposal is a read; the test pins the row's figures identical before and after). The confirm trail: filing an F7 lands the declaration's additive `f7_proposal` key (the M-02 delta-trail shape). The web: the F7 DRAFT row's "Proposed figures" dialog. **A live find fixed on the way: `POST request-f7/` was documented in the API guide but UNROUTED** (the service seam existed at P111, no view/URL — the unrouted-seam class) — the endpoint now exists, proven live by minting the DRAFT F7 through it for the 1640 capture.

**2. Leg B — the breach-corpus gauge (M-06):** `corpus_status(purpose)` — `{loaded, corpus_entries}` (the booleans-and-integers-only unauthenticated hygiene) on BOTH health bodies' additive `breach_corpus` block (the P134 precedent) + the `ledgersg.W097` boot WARNING (the boot never fails — the availability doctrine; fail-open at request time stays). The off-state is now visible at boot and on `/api/v1/health/` forever — verified live on the restarted server.

**The live finds worth knowing:** the unrouted request-f7 (the documented-but-missing endpoint class); the short↔long box-key mapping; the column defaults are zeros not NULL; the declaration's 4dp canonical form; the P122 production-settings fixture pattern; the eslint OOM (the retry with `--cache` passes); a P152 leftover unescaped apostrophe (escaped); and the comma-form README total (the third occurrence — the batch script must replace both forms).

**Verification (all executed):** pytest **2685** · vitest **1039/1039** · tsc/eslint/ruff 0 · mypy ratchet OK (702/823) · e2e:full **86/86** (exit 0, first run) · rls_smoke **13/13** · the corpus gate 4/4 (badge **3810** — computed by Python, never hand-typed) · mobile-nav 17/17 + translate PASS. `.env.example` unchanged (no new config knobs).

**Deliverables:** the [P153 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P153.md), [session_316.md](/home/z/my-project/ledgersg/docs/session_316.md), the worklog entry, the API guide 3.86.0 + the P153 addendum, CHANGELOG 3.86.0, both posters, and the screenshots **1632-1639** (pixel-verified) + **1640** (the F7 proposal dialog).

**Forward register (P154):** M-01 (the 128-bit recovery codes) · M-03 (the email-verification gate — needs the deeper claim-function validation first); the myTax integration ADR.

**Push:** via the SSH wrapper — `remote verified: refs/heads/main @ c307919a == local HEAD`; the key material shredded in both copies.
