The workspace exists. Let me set up my task plan and refresh the workspace.
P131 is complete and pushed. Now I'm on the P132 sprint. Let me review the core docs and check the environment state.
The whole stack survived the recycle (PG 17, Redis, backend :8000, web :3000). Let me verify the backend substrate with the demo login and check DB state.
Backend healthy. Let me verify DB state via the established pytest path.
Environment verified. Per the standing convention, reproduce all baselines BEFORE any change. Running the full backend suite first.
Backend baseline: **2192 passed** (matches P131 state). Now the web gates.
vitest: **932/932**. Now tsc and eslint.
mypy ratchet: **682≤823** — matches. Now the env sweep and the mobile-nav probe.
**mobile-nav: 17/17 — the 89th consecutive verdict: NO TailwindCSS v4 bug.** All baselines reproduced (pytest 2192 · vitest 932 · tsc 0 · eslint 0/0 · ruff 0 · mypy 682≤823 · env sweep zero drift). Now the audit phase — let me study the two independent audit reports.
Now I have the full register. Let me validate the four P132 candidate findings against the current codebase — starting with M-06 (the AP-secret envelope).
**M-06 confirmed** — envelope exists, but no boot fail-closed check, no rotation runbook, no dual-read. Now validating M-07 (CSV companion disclosure).
**M-07 confirmed** — CSV stays byte-stable; no companion disclosure exists. Now M-02 (emit classification).
Now validating the remaining seams. Let me check the Peppol credential models for M-06.
Now let me study the `audit.log_change()` shared writer to understand org attribution for org-less tables (app_user, currency, exchange_rate).
All four candidate seams validated. Let me examine the M-02 flip sites in detail to confirm transaction safety.
All four legs validated against the codebase. Now let me map the corpus pins that move with a sprint.
All pins mapped. Let me check the skills catalog for the relevant audit skills per the briefing.
The relevant skills (`tdd`, `nextjs16-tailwind4`, `tailwind-patterns`, `agent-browser`) are already known from prior sessions. Now let me verify the DEPLOYMENT §12/§13 conventions for the new plan's doc legs.
Let me check how the existing DB-probing boot checks are tested (for the M-06 leg's test shape).
Now let me check whether the login path bumps `last_login` (it would interact with the new app_user trigger).
All seams validated. Now I'll write the P132 remediation plan in the house format.
Plan saved. Now executing **Leg A (M-01's second rung) RED-first**. Let me study the P131 coverage test conventions.
Now writing the Leg A RED suite. Let me check the conftest fixtures first.
Now writing the Leg A RED suite.
**RED confirmed: 13 failures.** Now the GREEN leg — the schema edits. First the `log_change` extensions:
Now the schema edits. Edit 1 — the three org-less fallbacks become name-guarded:
Edit 2 — the app_user redaction before the INSERT:
Edit 3 — the six triggers after the P131 block:
Now the version header bump and changelog:
Now the §13-ladder upgrade rung for existing hosts. Let me study the P131 rung's shape:
The schema edits are landed. Now let me extract and apply the v1.2.28 rung to both databases:
Both DBs at the v1.2.28 seam. Now the Leg A GREEN check:
**Leg A GREEN: 14/14.** Now the in-step version pins across the tree:
Leg A complete. Now **Leg B (M-06 — the AP-secret rotation)**. Let me study the P95 test conventions for the boot check:
Now writing the Leg B RED suite (M-06):
**RED confirmed: 11 failures.** Now the GREEN implementation — first the dual-read in `ap_crypto.py`:
Dual-read GREEN. Now the base knob and the production boot check:
Now the production boot check — after the E096 check:
Code legs green. Now the `.env.example` key and the DEPLOYMENT §12.6 runbook:
Now the DEPLOYMENT §12.6 runbook (after §12.5):
**Leg B GREEN: 14/14**, env sweep clean. Now **Leg C (M-07 — the CSV companion disclosure)**. Let me check the P107 export test conventions:
Now the Leg C RED suite:
**RED confirmed.** Now the GREEN — the view header:
Now the API guide note. Let me find the export section:
Now the export section update with the companion header:
**Leg C GREEN.** Now **Leg D (M-02 — the emit classification + critical flips)**. Let me study the P126 fail-closed conventions:
Now the Leg D RED suite. Let me check the service call shapes first:
**RED confirmed: 7 failures.** Now the GREEN — the four critical flips:
Now the two email_invitation sites:
Now the DEPLOYMENT §12.7 classification table:
The PDPA emissions sit OUTSIDE their atomic blocks — the flip needs them moved inside. Let me inspect each call site:
The fix: the emissions must move INSIDE their atomic blocks. Let me verify the hard-delete site's context, then restructure:
**Leg D GREEN: 11/11.** All four legs landed. Now the full-suite run — the moment of truth:
8 failures — the RLS conformance one is a live finding. Let me diagnose:
The rung's CREATE OR REPLACE dropped the `search_path` pin (the ALTER lives at L5042). Let me fix the rung + the 6 missed header pins:
Pin restored. Now add the re-assertion to the schema's P132 block so future rungs keep it:
Now the 6 missed header pins — let me see their assertion shapes:
Now the §13 ladder rung row in DEPLOYMENT (the drift gate):
**Full suite: 2235 passed** (2192 + 43 new). Now Leg E1 — the Docker-stack review round:
Docker gates 58/58 — posture intact. Now Leg E2 — the corpus batch. Manifest first:
Corpus gate green. Now the sandbox skill §8 and the AGENTS/CLAUDE heads:
Now the AGENTS.md and CLAUDE.md heads:
Now the AGENTS.md head:
Now the CHANGELOG entry:
Now the posters:
Now the DEPLOYMENT revision preamble:
Now the quality gates on the touched modules, then the second full-suite run:
The +1 is my untyped `app_configs` param. Let me annotate it:
**mypy ratchet: 682/823 — zero growth.** Now the full verification matrix — full suite ×2:
Now the backend restart (the post-change convention) with the canonical log path:
The 6 failures are the §9 inode trap — I `rm`'d the live log instead of truncating. Let me repair and re-run:
**e2e:full 81/81 ×2.** Now rls_smoke and the post-change mobile-nav probe:
The §9 lockout trap. Let me unlock the demo account:
**mobile-nav: 17/17 — the 90th consecutive verdict.** Now the second full-suite run (the ×2 convention):
All gates green. Now the screenshots — the session-275 pair (substrate compaction first, per the convention):
All pixel-verified. Now the worklog entry:
Now the session_275 log rewrite (the established convention — I rewrite it as my own sprint log):
Now the final gate re-run and the change-set review before commit:
The change set is complete. Now the final commit + push via the SSH wrapper. Let me read the push runbook:
All gates green. Now the final commit:
Push infra intact. Now materializing the operator key:
Dry-run green. Now the real push:
**Session 275 / P132 — Complete and Pushed.**

**Push: `13fecd85` on `main`** (remote-verified via the SSH wrapper; operator key shredded; working tree clean).

**The remediation (TDD RED-first, +43 backend tests → 2235; web 932 + e2e 81 unchanged; schema v1.2.28 — 35 objects / 117 policies unchanged):**
- **Audit 2's M-06** — the AP-secret rotation: the dual-read window (`AP_ENCRYPTION_KEY_PREVIOUS`, decrypt-only — old-key tokens keep transmitting while rows re-seal) + the `ledgersg.E097` production boot gate (invalid key / sealed-rows-no-key / rotation-drift each fail the boot) + the DEPLOYMENT §12.6 runbook (+14 tests).
- **Audit 2's M-07** — the CSV export's companion header `X-LedgerSG-Changed-Fields-From` (the CSV body stays byte-identical — the digest gate pins it) (+4 tests).
- **Audit 2's M-02** — the four critical emit flips (PDPA / breach-log / email-invitation emissions now atomic with their mutations, moved inside their atomic blocks) + the §12.7 published 18-site emit classification table + the log-keyed alerting convention (+11 tests).
- **Audit 2's M-01's second rung** — six core/gst audit triggers (app_user with the password hash redacted from the payload, org-anchored NULL; exchange_rate; document_sequence; organisation_setting; threshold_snapshot; organisation_peppol_settings): DB audit coverage 18 → 24 tables; core.currency excluded by design (+14 tests). **A live bug caught mid-sprint:** the rung's CREATE OR REPLACE dropped log_change's `search_path` pin (the ALTER lives outside the extraction) — the rls_conformance gate caught it; the rung now carries the ALTER inline.

**Your mobile-nav question: 17/17 — the 90th consecutive verdict, NO TailwindCSS v4 bug** (re-proven post-change).

**Verification (all green):** pytest **2235 ×2** · vitest **932/932** · tsc 0 · eslint 0/0 · ruff 0 · mypy **682 ≤ 823 (zero growth)** · e2e:full **81/81 ×2** · rls_smoke 13/13 · corpus badge **3248** · Docker static gates 58/58 · doc-truth gates green · env sweep zero drift (one new key: `AP_ENCRYPTION_KEY_PREVIOUS`) · screenshots 1304–1311 pixel-verified.

**Docs batch:** the P132 plan, CHANGELOG, manifest + corpus surfaces, AGENTS/CLAUDE heads (CLAUDE 2.129.0), DEPLOYMENT (preamble + §13 ladder rung v1.2.27 → v1.2.28 + §12.6 + §12.7), API guide 3.66.0, both posters, the sandbox skill (incl. the new §9 lesson), worklog, session log.

Deliverables: [REMEDIATION_PLAN_2026-12-08_P132.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-08_P132.md) · [P132_SESSION_275_SUMMARY.md](/home/z/my-project/download/P132_SESSION_275_SUMMARY.md)

**Next steps (P133 register):** M-01's remaining rungs (the transient security-artifact tables + the core.currency PK-shape design call), audit 1's F-01 option (2)/F-05/F-08/F-09, the M-03 GST-UI override panel — or whichever legs you prioritize. If you commit this transcript as your usual "update session log", the next session picks up cleanly.
Dry-run green. Now the real push:
**Session 275 / P132 — Complete and Pushed.**

**Push: `13fecd85` on `main`** (remote-verified via the SSH wrapper; operator key shredded; working tree clean).

**The remediation (TDD RED-first, +43 backend tests → 2235; web 932 + e2e 81 unchanged; schema v1.2.28 — 35 objects / 117 policies unchanged):**
- **Audit 2's M-06** — the AP-secret rotation: the dual-read window (`AP_ENCRYPTION_KEY_PREVIOUS`, decrypt-only — old-key tokens keep transmitting while rows re-seal) + the `ledgersg.E097` production boot gate (invalid key / sealed-rows-no-key / rotation-drift each fail the boot) + the DEPLOYMENT §12.6 runbook (+14 tests).
- **Audit 2's M-07** — the CSV export's companion header `X-LedgerSG-Changed-Fields-From` (the CSV body stays byte-identical — the digest gate pins it) (+4 tests).
- **Audit 2's M-02** — the four critical emit flips (PDPA / breach-log / email-invitation emissions now atomic with their mutations, moved inside their atomic blocks) + the §12.7 published 18-site emit classification table + the log-keyed alerting convention (+11 tests).
- **Audit 2's M-01's second rung** — six core/gst audit triggers (app_user with the password hash redacted from the payload, org-anchored NULL; exchange_rate; document_sequence; organisation_setting; threshold_snapshot; organisation_peppol_settings): DB audit coverage 18 → 24 tables; core.currency excluded by design (+14 tests). **A live bug caught mid-sprint:** the rung's CREATE OR REPLACE dropped log_change's `search_path` pin (the ALTER lives outside the extraction) — the rls_conformance gate caught it; the rung now carries the ALTER inline.

**Your mobile-nav question: 17/17 — the 90th consecutive verdict, NO TailwindCSS v4 bug** (re-proven post-change).

**Verification (all green):** pytest **2235 ×2** · vitest **932/932** · tsc 0 · eslint 0/0 · ruff 0 · mypy **682 ≤ 823 (zero growth)** · e2e:full **81/81 ×2** · rls_smoke 13/13 · corpus badge **3248** · Docker static gates 58/58 · doc-truth gates green · env sweep zero drift (one new key: `AP_ENCRYPTION_KEY_PREVIOUS`) · screenshots 1304–1311 pixel-verified.

**Docs batch:** the P132 plan, CHANGELOG, manifest + corpus surfaces, AGENTS/CLAUDE heads (CLAUDE 2.129.0), DEPLOYMENT (preamble + §13 ladder rung v1.2.27 → v1.2.28 + §12.6 + §12.7), API guide 3.66.0, both posters, the sandbox skill (incl. the new §9 lesson), worklog, session log.

Deliverables: [REMEDIATION_PLAN_2026-12-08_P132.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-08_P132.md) · [P132_SESSION_275_SUMMARY.md](/home/z/my-project/download/P132_SESSION_275_SUMMARY.md)

**Next steps (P133 register):** M-01's remaining rungs (the transient security-artifact tables + the core.currency PK-shape design call), audit 1's F-01 option (2)/F-05/F-08/F-09, the M-03 GST-UI override panel — or whichever legs you prioritize. If you commit this transcript as your usual "update session log", the next session picks up cleanly.
