Starting the P280 wave. Refreshing the workspace and centering on the handoff:
The owner pushed `docs/session_565.md` — merging and reading the handoff brief:
session_565 is my P279 narrative re-uploaded — the handoff is centered. Environment check + baseline, then scoping P280 from the register:
Environment intact (v1.2.93), baseline running. Scoping P280 — re-reading the register's candidate rows (R3's mixed-supply finding + P279's own MFA rider):
LSG26-M03 is the register's strongest remaining product row — the classification invents certainty. Grounding the design — reading `_supply_type` + the CHECK constraint + the MFA seam:
The defects + the fix are grounded. Checking the CHECK's rung form + the filing-MFA seam's shape + the position's status computation:
The seam shape is clear. Setting up the wave plan:
Writing the P280 plan:
Plan written. Reading the P263 classification tests' fixture idiom for the RED lane:
The fixture idiom is clear. Checking the contact helper, then writing the RED lane:
Writing the Wave A RED lane:
The RED lane is written. Finding the CHECK constraint's live name for the rung:
The name is found. Checking `ck_coverage_gst_only_standard`'s body (it may refuse a mixed row with GST):
The gst-only-standard CHECK must widen too (a MIXED row carries its SR component's GST). Writing the rung:
Now the `_supply_type` restructure. Reading the exact tail first:
Applying the `_supply_type` restructure:
Updating the docstring + the schema file's CHECK edits:
The version constant + the baseline check:
The baseline looks stalled on the same module as 10 minutes ago — checking:
It's moving (6 dots vs 3) — that module is just slow. Waiting:
30 failures — grouping (my concurrent edits raced it again; the P257/P263 pins are the expected fallout):
All 30 are the concurrent-edit class (the header flipped mid-run; the old module was already imported for the classification tests — they never saw the new code). Running the lane pre-rung (a6 is the rung's RED):
a6 is the honest rung-RED. Checking the a4 failures' shape:
The rate is a fraction (0–1), not a percent. Fixing the fixtures:
Two fixture finds — `chk_total_consistency` (the SR total) + `tax_code_id` NOT NULL. Checking the line's FK policy:
The FK is NOT NULL (a codeless line is DB-impossible) — re-aiming a3b to a unit stub + fixing the totals:
The stub's list needs an `.all()` (the code calls `doc.lines.all()`):
12/13 — only the rung's RED remains (a6, the CHECK refuses the markers). Applying the rung:
`supply_type` is VARCHAR(16) — the markers are 21/23 chars. Adding the column widening to the rung + the schema file:
The model's CharField must widen too:
**Wave A GREEN (13/13).** Now Wave B — reading the position's status computation:
Applying the Wave B fix (the review rows' own bucket):
Writing the Wave B/C lane rows. First the step-up minting idiom:
The idiom is clear. Checking how the view passes the sid:
The rider's shape is clear. Checking the MfaStepUpRequired rendering, then applying Wave C:
Now the Wave B/C lane rows:
The scope vocabulary is registered somewhere. Finding it:
Adding the scope to both frozensets (the P218 gate demands it) + checking the gate's pin:
The gate pins equality only — safe. Re-running the lane:
The pending row's deadline is past — it reads OVERDUE. Re-aiming the fixture:
The manual row's projected deadline collapses to the return's own filing date (past) — the honest verdict is OVERDUE. Re-aiming the assertion:
The key is `submission_status`. Fixing the lane:
**All 15 rows green** — Waves A+B+C complete. The fallout pass — the classification pins:
Two classes: a real bug in my restructure (the aggregate SR never counts when the lines list is empty — the original first branch's verdict lost) + the doctrine re-aims. Fixing the bug first:
The hoist disturbed the fall-through. Reading the current state:
The code reads right — running a3a alone to see the real error:
The flag initialisations live inside the `if lines:` block. Hoisting them:
Only the c4 doctrine pin remains — the honest re-aim:
All green. The version sweep + static gates, then the full run:
All clean. The full fallout run — nothing concurrent:
All 8 are the corpus re-pin (4758 total = 4743 + 15 lane rows). Doing the full re-pin:
Running the corpus gates:
All corpus gates green. The final clean confirmation run:
**4758/4758 GREEN.** vitest + tsc/eslint, then restart the stack on the current code + the e2e:
**e2e: 86/86 — the 45th consecutive mobile-nav proof!** Capturing the screenshots on the live stack:
Wrong cwd — re-running from apps/web:
All 5 screenshots valid. Writing the session docs + worklog:
The .env.example parity check, then commit + push:
The push failed — rebuilding the key + a pass-through shim and checking the error:
ssh isn't at /usr/bin/ssh. Locating the real binary:
No real ssh binary — the P274 shim must wrap the python wrapper. Reading it:
The working shim is a python SSH implementation. Reading its key handling:
## P280 Complete — pushed to `main` on GitHub (`14578c89..3919eb0a`)

Continuing from session 565's handoff: the re-audit found no new findings beyond the register, so **P280, "the classification honesty + the correction seam's step-up"** (the plan: [docs/REMEDIATION_PLAN_2026-12-20_P280.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P280.md)), took the register's strongest remaining product row — report 2's **LSG26-M03**: the supply classification *invented certainty* (positive aggregate GST immediately read one confident STANDARD_RATED; missing metadata became a confident zero-rated assertion).

### The waves (TDD, RED-first; 15 backend rows + a schema rung)
- **Wave A — the review markers (rung v1.2.93 → v1.2.94):** the coverage `supply_type` column widens VARCHAR(16) → (24); its CHECK admits `MIXED_REVIEW_REQUIRED` + `UNKNOWN_REVIEW_REQUIRED`; `ck_coverage_gst_only_standard` admits MIXED as a GST-carrying class. `_supply_type` restructured: the aggregate GST counts as the SR **component** (never pre-empts the composition count — a mixed SR+ZR document with positive GST reads MIXED); **2+ component families → MIXED; absent evidence → UNKNOWN** (never an invented zero-rated assertion); the pure families + the OVR identity quartet hold
- **Wave B — the position reads:** the review rows read `REVIEW_REQUIRED` + count *only* in the dedicated `review_required` bucket — **excluded from the compliant/overdue denominators until the source evidence resolves** (the rebuild re-classifies)
- **Wave C — the P279 register's rider:** `supersede_declaration` joins the deliberate statutory acts — `require_step_up` with the `coverage_correction` scope (registered in BOTH frozensets, the P218 equality gate holds); the typed 403 on a stale, absent or foreign-scope window

Notable finds: the tax-code rate is a fraction (`chk_rate_range` 0..1), the hoist bug (family flags initialised inside the lines block — the P257 c3 row caught the `UnboundLocalError`), the scope registry's typed refusal, the projected-deadline OVERDUE verdict, and the P257 c4 doctrine re-aim (the ZERO_RATED fallback *was* the invented label). The push needed the repo's own python SSH wrapper (this sandbox has no ssh binary) — the P274 shim repointed and the key shredded after.

### Measured gates (all green)
pytest **4758/4758** (0 failed, 0 skipped) · vitest **1377/1377** · tsc 0 · eslint 0 · ruff 0 · mypy holds **3428** · **e2e:full 86/86 (6.6m) — the 45th consecutive mobile-nav no-Tailwind-v4-bug proof** · schema **v1.2.94** · census holds **48/157** · badge **6221**

### Docs & artifacts
[session_566.md](/home/z/my-project/ledgersg/docs/session_566.md) + [completion report](/home/z/my-project/ledgersg/docs/P280_session566_completion_report.md), CHANGELOG 3.102.0, AGENTS/CLAUDE/README/PAD/poster (13 surfaces), both sandbox SKILLs + the hostinger SKILL, the docker runner + z-summary P280 row, DEPLOYMENT's ladder v1.2.94 row, **API guide P280 Addendum** (the two consumer-visible changes), worklog, .env parity confirmed, and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p280-login.png), dashboard, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED**: the component-level amounts preservation for mixed documents (the deeper rung — this wave's marker verdict is the report's own first fix shape), the statutory turnover monitor + the cohort/transaction-date ruling (both tax-owner rulings), the IRAS-exception policy beyond F7, the ledger families' retention policy, the GitHub metadata rows, the bounded-batch row (0.31s at 1k), your z-mirror rebuild (no feedback yet — a fresh initdb now lands v1.2.94 directly), and Django 6.1 (skipped per your instruction).
