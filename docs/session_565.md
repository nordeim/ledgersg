Starting the P279 wave. First, refreshing the workspace and centering on the handoff:
The owner pushed `docs/session_563.md` — merging and reading the handoff brief:
session_563 is my P278 narrative re-uploaded. Environment check + baselines, then scoping P279 from the register:
Environment intact (v1.2.92, all services up), baseline running. Scoping P279 — re-reading R2's declaration-supersession finding (the register's most consequential product row):
The finding is clear. Grounding the design — the coverage model's current shape, the P264 guard trigger, and the declare view:
The trigger's carve-out pattern is clear. Now the model's fields + the declare view + position reads:
The scope is grounded. Setting up the wave plan:
Writing the P279 plan:
Plan written. Writing the Wave A RED lane (the baseline runs meanwhile — no DB access from me):
Now the rung. Finding the unique constraint's name + the model's constraint form:
The unique is named. Reading the trigger's FINAL definition (the last CREATE OR REPLACE wins at load):
The trigger body is fully understood. Writing the rung script (v1.2.93):
The rung is written. Adding the model fields + checking the baseline:
Editing the model — the new fields + the partial unique condition:
Now the schema file — the CREATE TABLE columns, the trigger's final body, and the §P279a block. Locating the table body's forms:
Applying the schema file edits:
35 failures — my concurrent model edit raced the baseline (the ORM gained fields the DB lacks — the standing lesson again; the P278 gate at 4732 is the true baseline). Running the honest RED lane, then the rung:
RED confirmed (6/6 — the state machine is absent). Checking the 35's classes before moving on:
The 35 are all the concurrent-edit class (the schema header flipped mid-run + the unlinted script) — not real regressions. Applying the rung:
Partial uniqueness rides a unique INDEX, not a constraint. Fixing the rung + the schema file:
The verification's middle arm failed — checking the live index:
The index is right — the def normalizes with a paren. Fixing the verification to the predicate-based check:
Debugging the verification query directly:
The column is `indpred`. Fixing:
The rung landed (v1.2.93 on both DBs). Running the Wave A lane GREEN:
a1/a4/a6 pass. a2 hit the `now()` transaction-stability (the second flip is a frozen no-op — I'll re-aim it with a different reason), and the trigger RAISE may not map to `IntegrityError`. Checking the P264 house idiom:
The house idiom is `pytest.raises(Exception, match=...)`. Fixing the three rows:
**Wave A GREEN (6/6).** Now Wave B — reading `declare_document`'s service + view shape to mirror:
The create + validation shape is fully understood. Checking declare's audit emission tail, then writing the supersede service:
declare logs but doesn't audit. Checking the audit emission idiom for the correction's audit row:
The append idiom is clear. One constraint to check first — the audit action vocabulary (the CHECK constrains the words):
'VOID' fits (the vocabulary's own word). Checking the append_event entity whitelist:
Whitelisted. Reading the family's POST view idiom, then writing the service + view:
Writing the service — declare's `supersedes` param + the supersede method:
Now the supersede method itself — appending after `declare_document`:
Checking the imports + the view's CoverageError mapping:
Fixing the imports + the version constant, then the view:
Writing the supersede view + the URL route:
`_get_org` belongs to the other class — checking its shape to reuse:
The family idiom is `InvoiceNowCoverageView()._get_org(...)`. Fixing my view:
Static clean. Checking the coverage_position read (Wave C's target) + the P264 API test idiom:
The position query needs the ACTIVE filter. Checking the other read paths:
Only two paths need the ACTIVE filter — the position's rows + the rebuild's manual match. Reading the match block:
Three fix points total. Checking declare's duplicate gate too:
Applying the Wave C fixes — the ACTIVE filter at all three read points:
Now the Wave B/C lane. Checking the P264 API test idiom:
The idiom is clear. Writing the Wave B/C lane rows:
The append method's name differs. Finding it:
`emit`, not `append_event`. Fixing:
Checking the position's actual shape:
jsonb comes back as a string here. Patching the lane's parse:
**All 11 rows green** — the complete feature works. Static gates + the in-step version sweep:
mypy grew by 3 — the ratchet refuses. Finding them:
Fixing the F841 + the three mypy errors:
All clean. The full fallout run — nothing else touches the DB:
9 failures. Identifying them:
8 corpus rows (the re-pin) + one real row. Checking the real one first:
Standalone pass — a flake. The 8 corpus rows are the re-pin. Doing it fully:
Now the poster + the docker family:
Running the corpus gates:
All corpus gates green. The full clean confirmation run:
**4743/4743 GREEN — the full suite confirms!** vitest + tsc/eslint, then the e2e:
vitest 1377, tsc 0, eslint 0. While the e2e runs — the session docs + API addendum:
The e2e's bootstrap failed — checking why:
Leftover P278 dev servers blocked the e2e's substrate. Killing them + re-running:
A real boot error — the `superseded_by` FK clashes with `created_by`'s reverse accessor (pytest never runs the system checks; the runserver does). Fixing with a `related_name`:
Checks clean (the standing warning only). Verifying the lane + re-running the e2e:
The backend log is stale — the runner isn't even starting its backend now. Reading the runner's bootstrap:
The runner needs the daemonized backend pre-started (the P278 flow — my screenshot servers happened to be up then). Starting the stack properly:
**e2e: 86/86 — the 44th consecutive mobile-nav proof!** The dev servers are up — capturing the screenshots now:
The .env.example parity holds (14 entries, corpus-gated). Committing and pushing:
## P279 Complete — pushed to `main` on GitHub (`96922ee6..768456d0`)

Continuing from session 563's handoff: the re-audit found no new findings beyond the register, so this wave, **P279, "the manual declaration's controlled supersession"** (the plan: [docs/REMEDIATION_PLAN_2026-12-20_P279.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P279.md)), took the register's most consequential product row — report 2's **LSG26-H06**: the manual coverage declaration had *no controlled correction mechanism* (a wrong date/counterparty/amount stayed permanently operative; "none is an acceptable controlled accounting correction workflow").

### The waves (TDD, RED-first; 11 backend rows + a schema rung)
- **Wave A — the supersession state machine (rung v1.2.92 → v1.2.93):** the coverage document gains `declaration_status` (ACTIVE|SUPERSEDED), the `supersedes_declaration_id` self-FK chain, and the reason/at/by columns; the P264 unique key narrows to ACTIVE rows (a **partial unique INDEX**); the manual-evidence guard's third carve-out — the **one-shot supersession flip** (every other column frozen; the DELETE arm stays absolute — the chain never deletes)
- **Wave B — the correction transaction:** `supersede_declaration` — the successor row validates through `declare_document`'s **own** path (no second basis), the terminal flip, and the **VOID audit row land atomically** — a correction that cannot be audited does not happen. The API route `POST invoice-now-coverage/{id}/supersede/` (CanFileGST) with the typed refusals (already-superseded 400, non-manual 400, reason-required 400, the cross-org 404)
- **Wave C — the effective-successor reads:** the coverage position, the rebuild's match, and the declare duplicate gate all filter `declaration_status='ACTIVE'` — the report's "position reads must use only the effective successor while preserving the entire chain"

### Measured gates (all green)
pytest **4743/4743** (0 failed, 0 skipped) · vitest **1377/1377** · tsc 0 · eslint 0 · ruff 0 · mypy holds **3428** · **e2e:full 86/86 (6.9m) — the 44th consecutive mobile-nav no-Tailwind-v4-bug proof** · schema **v1.2.93** · census holds **48/157** · badge **6206**

Notable finds: a partial unique can't ride `ALTER TABLE ADD CONSTRAINT` (the index form), the same-transaction `now()` stability (an identical re-flip is a frozen no-op), the trigger-RAISE→`Exception` idiom, `AuditEventLog.emit`, `pg_index.indpred`, and the ORM reverse-accessor clash that only the runserver's system checks catch — the e2e's runner also expects the backend pre-started (the flaky-boot chase ended there).

### Docs & artifacts
[session_564.md](/home/z/my-project/ledgersg/docs/session_564.md) + [completion report](/home/z/my-project/ledgersg/docs/P279_session564_completion_report.md), CHANGELOG 3.101.2, AGENTS/CLAUDE/README/PAD/poster, both sandbox SKILLs + the hostinger SKILL, the docker runner + z-summary P279 row, DEPLOYMENT's ladder row, **API guide P279 Addendum** (the full route contract), worklog, .env parity confirmed, and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p279-login.png), dashboard, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED** (next wave candidates): the statutory turnover monitor (a tax-owner ruling), the cohort/transaction-date ruling, the stored mixed-supply classification, the IRAS-exception policy beyond F7, the ledger families' retention policy, the GitHub metadata rows, the measurement-backed bounded-batch row (0.31s at 1k), the filing-MFA seam extension to coverage corrections (a one-line rider), your z-mirror rebuild (no feedback yet — a fresh initdb now lands v1.2.93 directly), and Django 6.1 (skipped per your instruction).
