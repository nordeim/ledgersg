I'll start the P150 remediation cycle. First, let me set up a TODO plan and refresh the workspace.
`session_311.md` is the user's record of my P150 work — no new directive. This is **session 312 / P151** (canonical screenshots 1600-1607 + sprint 1608 per the formula). Starting the baselines + reading the H-02/M-02 details:
The `file_return` seam is fully mapped — the declaration's design is clear. Checking the baselines + the remaining seams (amend_return + the P145 dialog):
The Leg B seam is mapped (the P145 dialog). Checking the baselines:
All baselines exact (2642 / 1013 / 17-17 / translate — verdict #110: no TailwindCSS v4 bug). Writing the P151 plan:
The P151 plan is saved. Leg A RED — checking the box-field list + the filing-test fixture pattern:
The cwd drifts — using explicit cd from now on. Finding the model + the ordered box list:
`_BOX_KEYS` gives the ordered 21. Checking the detail serializer's class + the payment block (the declaration's read surface):
The design is complete. Writing the Leg A RED suite:
RED proof (8/8). Checking the amend view's call + writing the GREEN patch:
The table name differs — checking the model's `db_table`:
The table is `gst."return"` (the model's db_table is schema-qualified). Fixing the script (the table name + skip-if-landed guards):
Step 2a may have double-applied (the crashed run's variant + this run's). Checking:
Two rung blocks confirmed. Removing the bad first variant:
Two finds: the review gate (my fixture) + the immutability trigger (the declaration write). Reading the trigger:
The trigger's amendment clause needs `filing_declaration` in its sanctioned set. Patching the trigger + the review-gate test:
The failing test's own fixture trick (a direct `.update` on a FILED row) violates the immutability. Rewriting the pre-rung test to create the legacy row directly:
**Leg A GREEN (8/8).** The churn census:
The 1-each pin family. The version succession bump + the ladder row:
**FULL BACKEND GREEN: 2650.** The quality gates + Leg B:
Both gates pass (686/823 within the headroom). Leg B — the F5BoxesPanel's shape for the hash disclosure:
Leg B — the RED suite first (the card + the checklist):
RED proof. Writing the GREEN — the card + the checklist + the wiring:
tsc passes (via the cast). Adding the field properly to the detail type + running the suite:
My mock's shape is wrong — mirroring the P145 file's exact pattern:
**Leg B suite 4/4.** The full frontend round:
**FULL VITEST 1017.** Restarting the backends (the new code) + the e2e run:
rls_smoke 13/13. The e2e run + the docs batch in parallel:
The 1608 sprint capture can run now (the demo book ≠ the e2e's per-run book):
The first File button is disabled (a DRAFT row). Fixing to pick an enabled one:
1608 captured. Checking the e2e:
The e2e at 35/86 clean. Writing the session record + worklog while it finishes:
**E2E:FULL 86/86** (exit 0, first run). The canonical captures + the docs batch:
The manifest's badge_total reads 3,753 (not 2,753). Inspecting:
My arithmetic error — 2650+1017+86 = **3753** (the script's Python was right; my manual edits used 2753). Fixing all the surfaces:
**The corpus gate 4/4.** The final commit + push:
The session is complete — all commits pushed to `main` and the remote verified at `5bcc37ee`. Here is the final report.

## What this session (312 / P151) did

Your `e476c358` commit carried `docs/session_311.md` (the record of my session-310/P150 work — no new directive), so this session followed the standing cycle. The baselines reproduced exactly (pytest 2642, vitest 1013, mobile-nav 17/17 — verdict #110: no TailwindCSS v4 bug, translate PASS), then the register's #1 lane ran as P151 — **H-02 (the short-term fix) + M-02**, the structured filing declaration, closing both findings with one JSONB rung plus the H-02 phase-3 checklist UI. The schema rung **v1.2.40** (COLUMN-ONLY + a FUNCTION-BODY rider: the census unchanged at 39/129/34).

**1. Leg A — the structured filing declaration (H-02 short-term + M-02):** `gst."return".filing_declaration` (JSONB), written once at the FILED transition — the 21 boxes as filed, the computed snapshot (pre-override) with its SHA-256 (the tamper evidence, recomputable by anyone from the declaration's own snapshot), the structured overrides array (`{box, computed, filed, reason, filer, at}` — M-02's own query surface for "all filings with Box 6 overrides > $X"), the myTax confirmation, and the amendments array (`amend_return` appends structured entries; the view threads the filer). The notes line is retained for display; the pre-rung rows stay NULL (the honest state). The 8-test suite.

**2. Leg B — the filing checklist UI (the H-02 phase-3):** the P145 filing-confirmation dialog gains the three-step checklist (**transcribe** the figures into the myTax Portal → **confirm** the acknowledgement → **receipt**: the filed record keeps the computed-snapshot hash), and the `FilingDeclarationCard` on the FILED row's expanded panel (the confirmation, the truncated hash with the full value in the title, the override/amendment counts, the verification recipe). The 4-test vitest suite.

**The live finds worth knowing:** the immutability trigger blocked the declaration write on the amendment transition (the trigger's sanctioned set grows by one column — the P149 lesson's mirror); the review gate's fixture shape (the override test must ride REVIEWED); the pre-rung row must be simulated at INSERT (a direct UPDATE on a FILED row violates the trigger itself); the P145 test-mock law (`currentOrg` + `hasPermission`); and one honest arithmetic slip on my side — the badge total 2650+1017+86 = **3753** (the manifest's Python was right; my manual "2753" edits were wrong) — caught by the corpus gate and corrected on every surface.

**Verification (all executed):** pytest **2650** · vitest **1017/1017** · tsc/eslint/ruff 0 · mypy ratchet OK (686/823) · e2e:full **86/86** (exit 0, the first run) · rls_smoke **13/13** · the corpus gate 4/4 (manifest 2650/1017/86, badge **3753**) · mobile-nav 17/17 + translate PASS. `.env.example` unchanged (no new config knobs).

**Deliverables:** the [P151 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P151.md), [session_312.md](/home/z/my-project/ledgersg/docs/session_312.md), the worklog entry, the API guide 3.84.0 + the P151 addendum (the declaration block + the SHA-256 verification recipe for CLI users), CHANGELOG 3.84.0, both posters, the DEPLOYMENT §13 v1.2.40 ladder row, and the screenshots **1600-1607** (pixel-verified) + **1608** (the filing checklist dialog).

**Forward register (P152):** H-03 (DNC parity CI) · M-04 (F7 assist) · M-05 (parity CI) · M-06 (the corpus gauge); the myTax integration ADR; M-03 (the email-verification gate).

**Push:** via the SSH wrapper — `remote verified: refs/heads/main @ 5bcc37ee == local HEAD`; the key material shredded in both copies.
