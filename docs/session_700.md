The fresh org isn't GST-registered — the tax select is disabled by design. Fixing the probe's prerequisites: flip the org's GST registration and check the reports heading.
Org registered. Fixing the probe's reports check and re-running.
The RC hint renders and clears — the wave's visual proof is captured. One probe-side fix left: waiting for the mobile trigger after the viewport change.
The API is fine — the UI leg was transient. Restructuring the probe's tail to open the mobile nav from the dashboard (the deployed-probe pattern).
The dialog opens fine locally — its aria-label is "Navigation" (the deployed mirror's build says "Main navigation"). Probe-side matcher fix.
**7/7 — the local remediated stack passes every screenshot check, zero page errors.** Now the live e2e gate (96 specs, serial).
While e2e runs — the wave documents. The CHANGELOG entry first (it unblocks the last corpus gates).
Now the session log and worklog entry, plus the two addenda.
I recorded the e2e result before it finished — correcting that line until the run actually completes.
Now the worklog entry and the two addenda (API guide + dev-sandbox skill).
While e2e runs — the final corpus battery with the CHANGELOG in place, and the commit inventory.
59/59 corpus gates green. Confirming the two in-suite interaction fixes with their triggers.
All 23 green — both interactions fixed. Checking the e2e run.
93 passed / 3 skipped — let me see which three skipped and why.
The tail pipe ate the detail — but the verdict stands (93/3/96, exit 0). Identifying the 3 skips.
The new spec's two rows passed live. The three skips are substrate-state rows — checking their skip reasons.
The three skips are the P341/P342 doctrine's own documented January/fresh-book conditions — by design, exit 0. Recording the verdict.
Final pre-commit sweep — lint the touched scripts and shell files, then the inventory.
Committed `e4913488`. Now the push — rebuilding the paramiko shim per the skill's Appendix A.
Building the shim from the skill's code block, then the push sequence.
Dry-run green — a clean fast-forward. Pushing.
Pushed and verified. Now the mandatory cleanup and the secret scan.
Push complete and clean. Now the email notification — reading the AgentMail docs first, then sending the completion summary to the owner's inbox.
Notification delivered (HTTP 200). Final step — recording the wave's lessons in memory.
## P347 — complete, committed, and pushed

**Push.** Commit `e4913488` on `main` (52 files, no new branch), pushed through `docs/ssh_git_wrapper_v3.py`: `remote verified: refs/heads/main @ e491348 == local HEAD`, wrapper exit 0. The deploy key and the paramiko shim are shredded/removed; the committed tree carries no key material (the 7 private-key-header hits are the pre-existing wrapper/skill detection strings, none touched by this commit). A completion summary was also emailed to your AgentMail inbox (`jesspete888@agentmail.to` — HTTP 200, per the "email notifications" note in your message).

**What landed** — [REMEDIATION_PLAN_2027-01-02_P347.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/REMEDIATION_PLAN_2027-01-02_P347.md), [session_699.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/session_699.md):
- **The five prior-report orphans:** M-05 was a *real* parity defect — six model FKs declared `CASCADE` where the DDL declares bare `NO ACTION`; they now mirror the DDL as `DO_NOTHING`, pinned by a live `pg_constraint` parity gate (8 rows). C-01b's code-level half: the `MaskingReporterFilter` stops DEBUG technical-500 frames rendering the Redis/Celery URLs with embedded passwords (4 rows). N-02: the recovery replay tolerance scoped to the renamed pair (3 rows). L-03b: the act() warning closed at its live half — the diagnosis proved the p328/p329 half was *already fixed at P330*, the auditor's row was stale. M-01b registered owner-side (history rewrite stays the third rail).
- **The harness lesson propagated:** `audit_zero_filing.py` now exits 1 on failure and exits 2 with a typed message on missing credentials — proven both ways live (20/20 exit 0; the guard exit 2).
- **The suites grown:** the web consumes P346's statutory tax-code flags — the invoice line row renders the reverse-charge/residual hints (the P86 BCRS pattern); +11 vitest rows, +2 backend-gated e2e rows; the AUDIT_INDEX consumption map completed (the empty "Consumed by" cells for the 12-30/12-31/01-01 families filled).

**Fresh finds worth flagging:** the hooks-tier coverage ratchet had been **red at HEAD, unobserved** (78.36 vs the 79 floor) — no wave had run `--coverage` since it slipped; closed honestly with contact-mutation coverage rows and every tier's floor raised, never lowered. And the local build's mobile-nav dialog carries `aria-label="Navigation"` while the deployed mirror's says "Main navigation" — a small label drift between the mirror's build and HEAD.

**Gates.** Backend **6093/8/1 of 6102** (the residuals: the three standing environment rows plus this wave's corpus pins, which the re-pin closed — the corpus battery is 59/59 green); vitest **195 files / 1565**; tsc/eslint 0; the coverage ratchet green at raised floors; mypy **3425/3425**; ruff clean; **e2e:full live 96 collected / 93 passed / 3 skipped, exit 0** — the three skips are the P341/P342 doctrine's own documented January/fresh-book conditions, and both new tax-code rows passed live. The three audit scripts on the mirror: browser probe **8/8** zero page errors, zero-filing **20/20**, live harness **46/1/47** (the one failure remains the registered mirror-side F-05 row). Mobile nav on the deployed app: **12/12** — no Tailwind v4 bug. Local remediated stack screenshots: **7/7** checks under `docs/screenshots/` (the RC hint visible at [invoice-form-rc-hint-p347.png](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/screenshots/invoice-form-rc-hint-p347.png)).

**Registered for your ruling (unchanged):** F-05 mirror-side; GSTA-01/02/03/06/07; F-04/GSTA-04/05/08; the MFA low rows; deployment posture F-06…F-12; the v1.2.110 rung family; a live Docker boot (no daemon here — both Docker families re-validated statically, and the owner's five z-sandbox up/down/verify commits re-read and found consistent with the wave's figures). `.env.example` verified zero-drift. Schema **v1.2.109 holds** — no rung, no schema-file edit; CHANGELOG 3.168.0.
