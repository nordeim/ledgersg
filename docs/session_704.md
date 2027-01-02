`session_702.md` is again the owner's verbatim capture of my P348 completion — no new code, no rulings, no reports. So this is wave **P349 / session 703**: audit P348's own changes fresh, run the standing loop, and advance the register where facts (not rulings) are the blocker — MFAA-06 (the next MFA row) and the GSTA-01 statutory fact (the revised IRAS form's effective date, which the delegated audit could not find). Starting with the standing loop.
The mirror's web tier recovered (the P348 throttling was transient). Now the live harness and mobile nav.
The same cwd quirk as P348 — re-running the harness with an explicit path.
The standing loop is fully green (20/20, 8/8, 46/1/47, 12/12). Now the web gates and the P348-fresh audit.
All web gates green. Now the MFAA-06 triage — reading the passkey finish and refresh-rotation paths.
`CORSJWTAuthentication` doesn't check `is_active` either. The key question: does the deactivation flow itself kill sessions (the six-event security stamp)? Checking.
MFAA-06's mechanics are now fully mapped: `is_active` is an operator-level flag (no product surface writes it), the passkey *begin* refuses it (:739) but the *finish* doesn't re-check (the 120s challenge window), and the refresh rotation never checks it — though it *does* check the P229/P243 epoch stamps, and user deactivation is **not** one of the six epoch-firing events. The forced-reset arm in the very same rotation function is the exact precedent for the fix. Before writing the plan — the GSTA-01 fact-finding (the revised IRAS F5 form's effective date, the fact the delegated audit could not find).
The 2026 third-party guides say the F5 has **15 boxes** (LedgerSG carries 21, the pre-revision numbering). Let me read IRAS's own pages for the effective date and box mapping.
The PDF renders as images — extracting the text layer instead.
The statutory fact is established — the current F5 carries 15 main boxes with lettered sub-boxes (10a-c, 13a/b, 15a-d), per the 29 Dec 2026 e-Tax Guide revision. Reading the full revision history for when the box references first changed.
The statutory fact is established: the box renumbering rode the **30 Sep 2022 edition** of the e-Tax Guide, effective with the **1 Jan 2023** filing periods (the LVG/RC regime start) — the current form is 15 main boxes with lettered sub-boxes. GSTA-01's ruling now has its fact. Reading the rotation's user-fetch edge (the None case) to design MFAA-06's fix precisely.
The fix design is clear — the forced-reset arm is the exact precedent. Finding the finish's user binding to place its guard.
The finish binds `user = row.user` at :963; the P197 verified-email precedent (login/passwordless gated, step-up bounded by the access TTL) gives the exact placement doctrine. Writing the P349 plan.
Now Wave B1 — the RED gate. First, the house fixtures for the refresh-rotation and passkey-finish tests.
The full harness is in hand. One detail — the login's own deactivation refusal copy (the code + message to mirror).
Writing the RED gate.
PG refused connections — the server died. Restarting it.
PG recovered (50 domain tables intact), Redis alive. Re-running the RED gate.
RED on exactly the two defect rows (SimpleJWT's own warning confirms it: "Creating token for inactive user"), GREEN on the two doctrine rows — the intended shape. Now B2, the two guards.
4/4 GREEN. The regression sweep over the auth/webauthn/mfa families.
All clean — the ratchet holds at 3425, the gate 4/4. Now Wave C: the GSTA-01 mapping needs LedgerSG's own box labels.
LedgerSG's full box surface is mapped. Writing the GSTA-01 fact baseline.
Wave C done. Launching the full backend suite, then the corpus re-pin while it runs.
Now the CHANGELOG 3.170.0 head, then the corpus gates.
63/63 corpus gates green. The session log, worklog, and addendum while the suite runs.
Now the local stack and the P349 screenshot set.
**6105/4/1 of 6110** — the count lands exactly. The four failures resolve as the three standing environment rows plus the audit-index timing artifact (the suite launched before the provenance edit; the battery after it is 63/63 green, verified above). Finalizing and committing.
Pushed and verified. The cleanup, the secret scan, and the notification email.
The wave is complete. Recording the one recurring environment lesson in memory.
## P349 — complete, committed, and pushed

**Push.** Commit `f15a42c5` on `main` (35 files, no new branch), pushed through `docs/ssh_git_wrapper_v3.py`: `remote verified: refs/heads/main @ f15a42c == local HEAD`, wrapper exit 0. The deploy key and shim are shredded/removed; the tree carries no key material (the 7 header hits are the pre-existing wrapper/skill strings, none touched). The completion summary was emailed to your AgentMail inbox (HTTP 200).

**MFAA-06 closed test-first** — the register's next MFA row. A deactivated user's sessions now die: the refresh rotation refuses **and blacklists** the presented token (the typed `account_inactive` refusal — the forced-reset arm's own shape in the same function), and the passkey login finish re-checks `is_active` before the mint. The step-up arm is deliberately ungated (the P197 access-TTL doctrine). RED was observed on exactly the two defect rows — SimpleJWT's own warning ("Creating token for inactive user") confirmed the mint — and the ten auth/webauthn/mfa regression families (136 rows) stayed green.

**GSTA-01's missing statutory fact established** — [GSTA01_BOX_LABEL_FACTS_P349.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/GSTA01_BOX_LABEL_FACTS_P349.md): the F5 box renumbering rode the **30 Sep 2022 edition** of IRAS's e-Tax Guide (revision item (xvii)), effective the **1 Jan 2023 filing periods**; the current form is 15 main boxes with lettered sub-boxes. Boxes 1–9 are identical in both numberings — the divergence is confined to the declaration boxes 10–21, fully mapped. The recommendation is (a) relabel the presentation layer (no schema rung); **the ruling stays the tax owner's** — the arithmetic is untouched either way.

**Gates.** Backend **6105/4/1 of 6110** — the four resolve as the three standing environment rows plus the audit-index timing artifact (the corpus battery after the re-pin is 63/63 green). Vitest 195/1565 with the coverage ratchet green; tsc/eslint 0; mypy holds at 3425/3425; ruff clean. The standing loop on the mirror: zero-filing **20/20**, browser probe **8/8**, live harness **46/1/47** (the one failure the registered F-05 row), mobile nav **12/12** — no Tailwind v4 bug, and the mirror's web tier recovered from the P348 throttling. Local stack screenshots: **7/7** under `docs/screenshots/*-p349*`.

**Also:** PostgreSQL died between waves and was recovered in place (the data dir survived; the census verified before any run) — noted in the dev-sandbox skill addendum.

**Registered (both baselines now standing for your rulings):** MFAA-05 and GSTA-01; plus F-05 mirror-side; GSTA-02/03/06/07; F-04/GSTA-04/05/08; MFAA-01/02/04/07; F-06…F-12; the v1.2.110 family; M-01b; a live Docker boot. Schema **v1.2.109 holds**; CHANGELOG 3.170.0 — [session_703.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/session_703.md), [REMEDIATION_PLAN_2027-01-02_P349.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/REMEDIATION_PLAN_2027-01-02_P349.md).
