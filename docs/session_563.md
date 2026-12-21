Starting the P278 wave. First, refreshing the workspace and centering on the handoff:
The owner pushed `docs/session_561.md` — merging and reading the handoff brief:
session_561 is my P277 narrative re-uploaded. Environment check + baselines + scoping from the register:
Environment intact (v1.2.91, all services up), baseline running. Scoping P278 — reading the register rows' exact report asks:
Reading the two candidate findings in full (R1's OPS-01 + R2's LSG26-M05):
Scoping P278 — checking UI-02's current state + the CASCADE inventory on the statutory families:
UI-02 is remediated. The statutory chain's FK rules — checking the coverage/transmission FKs:
The statutory chain's CASCADE inventory is clear. Checking the rung script idiom (the latest):
Writing the P278 plan:
Plan written. Checking the family model names for the RED lane:
All models located (`GSTReturn`, `PeppolTransmissionLog`, `InvoiceNowCoverageDocument` in apps/peppol, `RetainedAsset` in core). Writing the Wave A RED lane:
Checking the baseline finished, then running the RED lane:
The baseline's still running — I'll prepare the rung script meanwhile (no DB access). Reading the P265 rung's shape:
The rung mechanics are clear. Writing the rung script + locating the schema file's FK lines:
The FKs are inline/unnamed in the schema file. Finding their forms:
All 10 FK lines mapped. Applying the schema edit by exact line number:
Writing the rung script:
Checking the baseline before touching the DB:
The baseline looks stalled. Checking the process + DB state:
The baseline is genuinely hung (log frozen at 415 lines, a connection stuck on RELEASE SAVEPOINT ~15m). Killing it — the final clean run is the truth (the standing lesson):
The schema file flipped. Running the RED lane (before the rung — it must fail):
RED confirmed (the DID-NOT-RAISE rows) + my fixture-shape errors. Checking the real field names:
Quick update: the RED lane exposed my fixture-shape guesses — I've now mapped every model's real fields (the coverage model needs `direction/channel/document_type/document_ref/supply_type/deadline`, RetainedAsset uses `return_obj`, the transmission log's `document_id` is a raw UUID). Reading the last two constants, then fixing the lane:
All shapes mapped. Rewriting the lane with the correct fixtures:
The RED is clean (6 DID-NOT-RAISE). Fixing a4's NOT NULL booleans, then applying the rung:
The dev DB flipped; the test DB has an orphan from the killed mid-flush baseline. Cleaning the orphans, re-applying:
The rung landed on both DBs (v1.2.92 stamped). Running the lane GREEN:
Two fixes — the savepoint around the aborting deletes + a8's committed-world cleanup (and clearing the stale Z08):
**Wave A GREEN (8/8).** Now Wave B — the coverage rebuild's entry point + existing perf idioms:
The seeding idiom is clear (InvoiceDocument + TaxCode + Account + InvoiceLine). Writing the benchmark module:
Running the benchmark (the honest first measurement):
The rate CHECK rejected 9. Checking its range + the house idiom's values:
`bulk_create`'s UNNEST can't cast the enum. Rewriting the seed as raw SQL with explicit casts:
The ORM uses db_column aliases (issue_date→document_date). Fixing the raw SQL to the real columns:
**Wave B GREEN — and the measurement lands: 0.31s for the 1k rebuild (3,232 docs/s)**, far inside the ceiling. The batching stays REGISTERED (no proven need — the register's measurement-first answer). Static gates + the full run:
All clean. While the final runs — the corpus re-pin (no DB access):
Now the session docs + API guide addendum while the final pytest runs:
11 failures — the expected RESTRICT fallout. Identifying them:
Two classes — the corpus re-pin stragglers + the real RESTRICT fallout. Getting the assertions:
Root cause found — the schema file's own header + changelog block never got the v1.2.92 bump. Fixing the schema file first:
The ladder needs the v1.2.92 row + the schema file's tail block (the standalone apply path). Adding both:
The in-test pins need the in-step re-aim. Finding them all:
The full in-step sweep (~40 gate files — the house convention). First the schema file's other version mentions + the P275 historical pin check:
The constant + the full in-step sweep:
SIM117 (my nested `with`) + a README straggler. Fixing both:
SIM117 at the a8 body too. Fixing + checking the other two:
All corpus gates green. Now the three behavioral RESTRICT-fallout rows:
P119's row pinned the old cascade doctrine — the re-aim inverts it under the retention doctrine. Reading P114 + P264:
The doctrine-honest fix: the erasure's delete mode must refuse (typed) when statutory evidence rows block it. Reading the service:
The service's own row-11 doctrine says "the transmission evidence survives" — the rung now enforces it. The honest fix extends the floor guard. Reading `_hard_delete`:
The typed-gate pattern is clear. Reading the delete block's tail, then extending the gate:
The old comment assumed no FK — the rung makes row-11 enforceable. Extending the service's typed gate (TDD: the re-aimed tests follow):
Adding the kwarg to the constructor:
Now re-aiming the two tests honestly under the doctrine:
Both green. The last one — P264's declaration race:
The P264 failure is its own cleanup deleting an org with a return. Finding it:
The cleanup's old cascade assumption — re-aiming it to the P179 replica-mode idiom:
Leftover orgs from the failed cleanups — switching to `IN` + clearing:
All three behavioral modules green (42 passed). The final gates — static first, then the clean full run:
Four more corpus rows — the rung-history seed + two README forms. Reading the p244 test + the seed:
Adding the v1.2.92 fresh-boot seed + finding the two README rows:
The stamp predates the schema file's later edits — re-stamping with the live hash:
All fallout closed. The full clean confirmation run — nothing else touches the DB:
**4732/4732 GREEN — the full suite confirms!** vitest + tsc/eslint now, then the e2e:
eslint 0. While the e2e runs — a stale-form sweep + waiting:
**e2e: 86/86 — the 43rd consecutive mobile-nav proof!** All gates green. The screenshots:
All gates green + 5 screenshots valid. Committing and pushing:
## P278 Complete — pushed to `main` on GitHub (`a4bcdcd5..dfc848e8`)

Continuing from session 561's handoff: the re-audit verified every P277 remediation holds and found no new findings beyond the register — so this wave, **P278, "the statutory evidence chain's retention hardening + the coverage-rebuild measurement"** (the plan: [docs/REMEDIATION_PLAN_2026-12-20_P278.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P278.md)), took the register's two ruling-free rows:

### The waves (TDD, RED-first; 9 backend rows + a schema rung)
- **Wave A — the retention hardening (report 2's LSG26-M05: the five-year retention vs the cascade-delete design):** schema rung **v1.2.92** — **ten FKs flip CASCADE → RESTRICT** on the statutory evidence chain (the return, the document, the transmission log's org+document, retained_asset, settlement_allocation, the coverage document's org+gst_return). An org with live statutory records refuses deletion; the archived-org path is the honest cessation, its records readable through the RLS window (the lane's 8 rows). The honest fallout closed in-step: the **PDPA hard delete** with a live transmission log now answers the **typed 409** (`blocked_reason=statutory_evidence`) instead of the opaque 500 — the matrix's own row-11 doctrine ("the delivery evidence IS the record") enforced at the DDL; P119's old cascade pin inverted; P264's cleanup re-aimed at the P179 replica-mode idiom
- **Wave B — the rebuild measurement (report 1's OPS-01: "reasoned, not benchmarked"):** the 1,000-document period's full `build_coverage_ledger` walk **measured at 0.31s (3,232 docs/s)** under a 60s pathological-class ceiling — the bounded-batch reconciliation stays REGISTERED: no proven need at this scale

### Measured gates (all green)
pytest **4732/4732** (0 failed, 0 skipped) · vitest **1377/1377** · tsc 0 · eslint 0 · ruff 0 · mypy holds **3428** · **e2e:full 86/86 (6.5m) — the 43rd consecutive mobile-nav no-Tailwind-v4-bug proof** · schema **v1.2.92** · census holds **48/157** · badge **6195**

Notable along the way: the in-step sweep (schema header/changelog/END banner/seed + the §P278a tail block + the DEPLOYMENT ladder row + 41 test-file version pins + the poster + the README forms), a killed mid-flush baseline leaving test-DB orphans the rung's pre-flight caught, and the ORM's bulk-UNNEST enum-cast limit (the benchmark seeds via raw SQL).

### Docs & artifacts
[session_562.md](/home/z/my-project/ledgersg/docs/session_562.md) + [completion report](/home/z/my-project/ledgersg/docs/P278_session562_completion_report.md), CHANGELOG 3.101.1, AGENTS/CLAUDE/README/PAD/poster, both sandbox SKILLs + the hostinger SKILL, the docker runner + z-summary P278 row, DEPLOYMENT (the ladder's v1.2.92 step), **API guide P278 Addendum**, worklog, .env parity confirmed, and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p278-login.png), dashboard, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED** (next wave candidates): the statutory turnover monitor (calendar + prospective bases — a tax-owner ruling), the cohort/transaction-date ruling, the stored mixed-supply classification, the adjustment-posting workflow (the declaration supersession), the IRAS-exception policy beyond F7, the ledger families' own retention policy, the GitHub metadata rows, the bounded-batch reconciliation (now measurement-backed REGISTERED), your z-mirror rebuild (no feedback yet — a fresh initdb now lands v1.2.92 directly), and Django 6.1 (skipped per your instruction).
