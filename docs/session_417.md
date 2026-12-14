This is session 415 of the recurring LedgerSG task chain. Let me establish my plan and begin with the workspace refresh.
The remote advanced: `session_415.md` was added. Let me read it — it defines the current context:
`session_415.md` is the log of my previous continuation session — it confirms P207 delivered and pushed at `09d36d91`, and names the P208 candidates. The next wave per the forward register: **R9-M2 (four-eyes filing seam)** or **F-08/R9-L1 (envelope unification)**.

Let me update the todo, then read the P207 plan's forward register for exact P208 candidate details:
R9-M2's fix has three parts: (a) MFA-at-first-privileged-action or shorter window, (b) org-level maker≠filer toggle + documented single-user fallback, (c) doc claim fix. Let me validate the filing seam at this tree:
The P154 segregation gate exists with the member-count logic and explicit single-filer exception. Now let me survey the other P208 candidates at this tree — R9-M1's control-account half, R8-L2, F-06:
(b) is closed; (a) the control-account guard is open. Let me check the CoA model for system-account flags:
The model carries `is_system`/`is_control` flags. Let me check the schema seed for the system control accounts and then survey the remaining P208 candidates (R8-L2, F-06, R9-L2):
I now have the P208 landscape. The wave shape following the forward register: **Leg A = R9-M2 (four-eyes filing toggle + docs claim fix)**, **Leg B = R9-M1's control-account half**, **Leg C = R8-L2 (frequency-transition control)**, **Leg D = F-06 (BCRS-to-revenue guard + variance gating)**.

Let me verify the environment and launch the baseline matrix in the background:
The census is verified via the test connection. Let me launch the baseline matrix in the background and validate the four legs' code while it runs:
The registry pattern is clear. Now let me find the P154 gate tests and the docs claims about step-up-on-filing:
The docs claims are mapped. Now Leg B's code surface — the journal create serializer's validate:
The guard must apply to MANUAL entries only (system postings legitimately touch control accounts). Let me check the reversal path and the 6990 rounding account flags:
Critical finding: the `test_accounts` fixture sets `is_system=True` on ALL accounts — a fixture simplification that diverges from the real seed. The guard design must handle this. Let me check the real seed flags for 1600/4000:
The schema's own comment declares the intent: *"Control accounts (AR, AP) receive postings only from sub-ledger documents, not manual journals"* — the API just never enforced it. Now let me size the blast radius — MANUAL entries to system accounts in the test corpus:
Baseline is at 61%. The blast radius is ~20 files — I need to know which specifically post to the system accounts (1200/1600/2100/2600). Let me survey precisely:
Leg B's blast radius is confirmed (~18 files, honest in-step updates). Now Leg C's surface — the period status vocabulary for the frequency guard:
Leg C's shape is clear. Now Leg D — the BCRS deposit surface in the invoice line serializer:
All four legs are validated. Let me check one detail for Leg D — the account_type char column's population in the real seed:
All precedents confirmed — the Box-13 basis defines revenue-type as REVENUE+OTHER_INCOME via the FK/char COALESCE. Baseline check, then write the P208 plan:
Baseline still running. Let me write the P208 plan now while it completes:
Plan saved. Now let me study the P154 test structure for the Leg A RED design:
Baseline continues. Let me write the Leg A RED module now — first checking the exact structures:
Structures confirmed. Writing the Leg A RED module:
The baseline shows 1 failed / 3646 passed — a pre-existing failure in the remote tree! Let me identify it:
This test creates milestone returns relative to "today" — possibly a date-boundary flake. Let me examine the fixture:
The test passes in isolation — a state/order-dependent flake. Per the baseline discipline, let me re-run the full matrix to confirm while writing the remaining RED modules:
Now writing the Leg B RED module:
Following the P206 precedent (`tests/invoicing/test_journal_source_guard_p206.py`), my Leg B module goes there:
Now the Leg C RED module — the frequency-transition control:
Now writing the Leg C RED module:
Now the Leg D RED module — the BCRS guard + variance gate:
While baseline2 runs, let me study the settings serializer's validate() flow to place the census correctly:
The baseline is re-proven: the p186 flake did not reproduce; the 11 failures are my new Leg-A RED rows (9 — the registry doesn't exist yet) plus the P160 bare-lint gate catching my new files' style. Now let me measure the full RED across all four modules:
**Full RED measured: 18 failed / 11 passed** — exactly as designed across the four legs. Now GREEN. Leg A first — the policy service additions:
Now register the key in `POLICY_VALIDATORS` + `_POLICY_DESCRIPTIONS` and add the read helper:
Now the `_POLICY_DESCRIPTIONS` row for the new key:
Now the file_return strict arm in return_service:
**Leg A GREEN: 11/11 + P154 zero-drift.** Now Leg B — the guard in create_entry:
The `__import__` hack is wrong for the codebase style — cleaning it up with a proper Q import:
Now the fixture flip — mirroring the real seed's flags:
**Leg B GREEN: 6/6.** Now the corpus sweep — find the fixture-flip fallout:
The fallout is measured. Let me sweep each file — starting with test_ledger_endpoint:
The mechanical sweep: flip `["1200"]` → `["1410"]` (the non-system asset twin) across the affected files, preserving each test's intent:
Batch 1 green (49/49). Now the security + invariants families:
Let me diagnose and fix each failing file systematically — first the invariants family:
**Integration + invariants fully green (776/776).** Now the full matrix to catch stragglers:
The sweep is complete — only the Leg C + Leg D RED rows remain. Implementing Leg C — the frequency-transition census:
**Leg C GREEN + P207 zero-drift.** Now Leg D — the BCRS guard:
Now the variance gate in file_return — placed with the other gates before the FILED mutation:
All four legs GREEN. Now the critical zero-drift check — the P183 Box-13/BCRS family:
All BCRS-adjacent families green. Now the static gates — ruff first (the P160 honesty rows failed earlier on my new files):
All four legs GREEN (29/29), all ruff gates clean. Now mypy:
The tests count is +52 over the pin; my new files contribute 26. Let me fix my files' annotations first:
The pin holds pre-change (3441). Restoring my files and fixing all 26 annotations:
Now fixing the annotations in all three files with typing errors:
**Mypy pin holds: 3441/3441.** Re-verify everything after the annotations:
While the definitive matrix runs, the docs batch. First the CHANGELOG:
Now the P208 addendum section in the guide — the four-eyes policy key documentation:
Doc test green. While the matrix completes, continuing the docs batch — the corpus bump script:
The doc-test failure was already fixed (the run predates it). Diagnosing the two filing-related cross-family failures:
The p145 designed exit must now ride the REVIEWED attestation. Let me check the p156 failure too:
Both tests need the REVIEWED attestation inserted — the honest in-step update preserving each test's intent:
p145/p156 green. Launching the FINAL definitive matrix, then the remaining docs while it runs:
Corpus gate green. Now the heads and DEPLOYMENT §16:
**DEFINITIVE: pytest 3676/3676 — zero failures.** Now the web gates:
The full matrix is green. Now the rls_smoke (app-role HTTP regression):
rls_smoke 17/17. Now the screenshots — first restart the :8000 daemon onto the remediated tree:
Screenshots verified. Now the .env.example zero-drift verification:
Zero drift verified. Now the session log + plan checklist + worklog:
Now the worklog entry:
All gates green. Now the final review of the complete change set before commit:
Commit `4b2a1ecf` landed. Now the SSH-wrapper push:
The remote main is verified at `4b2a1ecf9b730412bb2e5473c954eb8ed89aee6a` — identical to local HEAD. The P208 wave is fully delivered and pushed.

## P208 session summary (session 416)

**The wave — the P207 forward register's named head, TDD-first (full RED measured 18F/11P before any fix):**

- **Leg A — R9-M2 (four-eyes filing toggle):** the new `require_four_eyes_filing` policy key rides the P157 registry; knob ON → `file_return` refuses reviewer==filer regardless of member census (the audit's one-second self-approval repro); the docs claims now state the 14-day grandfather window. The window-shortening half was deliberately not taken (owner policy decision — documented).
- **Leg B — R9-M1's account half:** MANUAL journal lines on system/control accounts (AR/AP/GST) now refuse with the typed `system_control_account` — the schema's own `is_control` doctrine finally enforced; the test fixture flipped to the real seed's flags, ~20 files swept in-step.
- **Leg C — R8-L2:** frequency transitions refuse while live returns exist; the IGDS monthly force bypasses by construction.
- **Leg D — F-06:** nonzero `box13_gl_variance` filing requires the REVIEWED attestation; BCRS deposits on revenue accounts refuse at the line serializer.

**Matrix:** pytest 3676/3676 (+29) · vitest 1312/1312 · e2e:full 86/86 (mobile-nav 17/17 — no TailwindCSS v4 bug) · mypy pin holds at 3441 · rls_smoke 17/17 · corpus badge 5074. **Committed `4b2a1ecf` (64 files, +2163) and pushed to main** via the SSH wrapper; the operator key was shredded.

**Next:** P209 candidates are registered in the plan's forward register — the envelope unification family (F-08/R9-L1) is the suggested next head.
