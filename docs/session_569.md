Starting the P281 wave. Refreshing the workspace and centering on the handoff:
The owner pushed `docs/session_567.md` — merging and reading the handoff brief:
session_567 is my P280 narrative re-uploaded — the handoff is centered. Environment check + baseline, then scoping P281 from the register:
Environment intact (v1.2.94), baseline running. Scoping P281 — re-reading the register's candidate rows:
The GitHub rows are branch-protection asks (owner-settings actions — keep REGISTERED). The P281 headline is the register's strongest remaining product row: **the component-level amounts preservation** (R2's first fix shape). Grounding the design — the build path + the scan's reuse:
Reading the build's existing-rows fetch + the census test's shape:
No dedicated census script — the census is measured live. Before writing the plan, the re-audit pass on the recent waves' edges: does the web UI render P280's new `REVIEW_REQUIRED` status?
**A real P280 gap found** — the dialog has no `REVIEW_REQUIRED` mapping (blank badge) and no `review_required` counter (invisible bucket). The wave takes shape. Reading the dialog's counter + row rendering to ground Wave B:
The scope is fully grounded. Setting up the wave plan:
Writing the P281 plan:
Plan written. Writing the Wave A RED lane:
Writing the rung script (v1.2.95 — the eight columns):
Now the code changes. Checking the baseline first:
The peppol family already ran — writing the code edits now (the schema file edit waits for the baseline to finish). The unified scan (one scan, both consumers):
The model fields + the build's desired dict + the position's read:
Checking the baseline before the schema edit:
3 failures — grouping (my concurrent edits raced it):
All 3 are the P281 corpus rows (my plan file landed mid-run). The schema file edit + the rung apply, then the lane:
The rung applied, but the schema file edit aborted at the version anchor (nothing written). Finding the P280 comment's actual form:
The column has no trailing comma (the CHECK rides the next line). Re-applying with the right anchor:
The stored value truncates at 16 — checking the live test DB column:
The components are right but the value is 16 chars — reading the model's field:
The model's `max_length=16` was never the supply_type field (my P280 replace hit the wrong field — a latent find!). But create stores full while a8's update path truncates — reading the build's update mechanics:
`bulk_update` shouldn't truncate — reproducing directly:
**Found it** — Django's `bulk_update` truncates at the model's `max_length` (the create path doesn't): the P280 field-widen hit the WRONG field. Finding the wrongly-widened one + fixing both:
**Wave A GREEN — 23/23.** Now Wave B (the web's review rendering):
Reading the dialog's row rendering (where the components disclosure goes):
Applying the Wave B web edits:
tsc clean. Reading the existing dialog test's fixture idiom for the vitest lane:
The existing fixtures lack `components` — the new `.length` read would crash them. Adding the defensive guard + updating the fixtures:
The existing 21 hold. Writing the Wave B vitest lane:
The label matches both the badge and the row status — using `getAllByText`:
**Wave B lane GREEN (4/4).** The version sweep + static gates, then the full runs:
Both runs going. Waiting for the measured counts:
**vitest: 1381/1381 (168 files)** — the predicted count. Waiting for pytest:
11 corpus rows + the p249 idempotence row (real fallout). Reading the three non-corpus rows:
The row passes alone — a suite-ordering interaction. Reproducing with the module:
The module passes alone — reproducing the interaction with the preceding module:
Both pairwise probes pass — reading the full-run's own failure line:
Running the whole coverage module family together:
The whole peppol family passes — the interaction is from outside. Extracting r3's actual error from the log:
`assert 3 == 1` — reading the r3 body to see what it counts:
r3 counts ALL rows with no org filter — querying the leaked rows directly:
The DB ends empty — the rows lived only in r3's transaction. Probing the modules that run just before p249:
All pass together — suspecting test-order randomization. Checking for pytest-randomly + the fixtures' scopes:
All function-scoped — but the log showed raw psycopg connections in `tests/integration/` (runs before peppol). Checking for coverage rows created on raw connections:
**Found it** — my own manual probe's cleanup never ran (the bulk_update failed mid-script), leaving 2 committed rows that the full run's r3 counted; the run's own later tests cleaned them. Verifying the DB is truly clean:
One probe return persists — removing it (the cleanup my aborted script never ran):
DB clean. Now the full corpus re-pin (the numeric-column claim moves 61→69 with the 8 new columns):
Running the corpus gates, then the final confirmation:
Fixing the TC001 + reading the other rows:
The stamp predates my schema-file edit — re-stamping with the live hash:
The historical docs keep their era-true figures; sweeping every remaining 1377 in the live surfaces:
All corpus gates green. The final confirmation run:
**4766/4766 GREEN** — the probe-pollution diagnosis confirmed (r3 passes on the clean DB). Restarting the stack on the current code + the e2e:
**e2e: 86/86 — the 46th consecutive mobile-nav proof!** Capturing the screenshots:
The cwd drifted. Re-running from apps/web:
All 5 screenshots valid. Writing the session docs + worklog:
Committing and pushing:
## P281 Complete — pushed to `main` on GitHub (`7070c7d7..f37fce64`)

Continuing from session 567's handoff: the re-audit found no new audit-report findings, but the standing instruction's own pass over the P279/P280 diff surfaces found a **real read-side gap** — P280 grew the position's vocabulary but the web's coverage dialog was never taught it. **P281, "the component composition + the review row's web rendering"** (the plan: [docs/REMEDIATION_PLAN_2026-12-20_P281.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P281.md)) took R2's LSG26-M03 **first fix shape** — the register's deeper rung — plus that gap.

### The waves (8 backend rows + 4 web rows + a schema rung)
- **Wave A — the component composition (rung v1.2.94 → v1.2.95):** the coverage document gains the eight per-family columns `component_{sr,zr,es,os}_{net,gst}` (NULL = the family absent); **the unified identity scan** — `_component_amounts` derives the per-family (net, gst) sums *and* `_supply_type` becomes its set-logic consumer (one scan, both consumers); the build's existing desired/diff/bulk machinery writes them (no new write shape); the position's rows expose the `components` list. A `MIXED_REVIEW_REQUIRED` row now carries its full composition for the operator's resolution
- **Wave B — the review row's web rendering:** the **REVIEW** badge (the P271 every-totals-member doctrine), the **REVIEW_REQUIRED violet tier** (never blank, never a red overdue alarm), and the **composition disclosure** on review rows ("SR 100.00 (GST 9.00) · ZR 100.00 (GST 0.00)"), with the `CoveragePosition` type grown + a defensive optional for older API responses

### Two notable finds
1. **A P280 latent bug, now repaired:** the P280 model field-widen hit `document_type` instead of `supply_type` (the first `max_length=16` in the file) — Django's `bulk_update` truncates at the model's `max_length` (the create path does not), so a rebuild's MIXED row stored as the 16-char `MIXED_REVIEW_REQ` and the six-value CHECK refused it. `supply_type` is now `max_length=24`, `document_type` reverted to its DB width, and the `SUPPLY_TYPES` choices grown with the markers
2. **The r3 mystery:** the first full run failed the unfiltered idempotence count (`assert 3 == 1`) while every pairwise probe passed — the cause was my own manual DB probe whose cleanup never ran (it aborted on the CHECK violation mid-script), leaving two committed rows. Cleaned, and the clean final confirmed

### Measured gates (all green)
pytest **4766/4766** (0 failed, 0 skipped) · vitest **1381/1381** (168 files) · tsc 0 · eslint 0 · ruff 0 · mypy holds **3428** · schema **v1.2.95** · census holds **48/157** · the numeric-column census **65 → 73** · **e2e:full 86/86 (6.4m) — the 46th consecutive mobile-nav no-Tailwind-v4-bug proof** · badge **6233**

### Docs & artifacts
[session_568.md](/home/z/my-project/ledgersg/docs/session_568.md) + [completion report](/home/z/my-project/ledgersg/docs/P281_session568_completion_report.md), CHANGELOG 3.103.0, AGENTS/CLAUDE/README/PAD/poster, both sandbox SKILLs + the hostinger SKILL, the docker runner + z-summary P281 row, DEPLOYMENT's ladder v1.2.95 row, the **API guide P281 Addendum** (the `components` member), worklog, .env parity confirmed, and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p281-login.png), dashboard, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED**: the statutory turnover monitor + the cohort/transaction-date ruling (both tax-owner rulings), the IRAS-exception policy beyond F7, the ledger families' retention policy, the bounded-batch row (0.31s at 1k), the normalized child-table composition (the alternative shape), the **GitHub metadata rows** (re-validated this wave as the branch-protection ask — an owner's repo-settings action a commit cannot perform), your z-mirror rebuild (no feedback yet — a fresh initdb now lands v1.2.95 directly), and Django 6.1 (skipped per your instruction).
