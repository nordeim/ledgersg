Starting the P277 wave. First, refreshing the workspace and centering on the handoff:
The owner pushed `docs/session_559.md` — merging and reading the handoff brief:
session_559 is my P276 narrative re-uploaded. Reading its tail + environment check:
Environment intact (v1.2.91, all services up). Setting up P277 — baselines + scoping the full FORCE RLS sweep:
41 FORCE RLS tables total. Checking the register's other measurement-first candidates (the rolling-quarter turnover basis):
LSG27-M09 has a display-honesty half that's actionable now. Checking the dashboard's current state:
The backend label exists. Checking the web card's display:
The card needs the display honesty (LSG27-M09's display arm). Checking the mixed-currency half (R3's ask) too:
The monitor sums base-currency columns (R3's ask is remediated at source). P277's scope is clear. Writing the plan:
Wave A — checking the four seeded families' minimal shapes:
Checking the four families' required columns for minimal seeding:
The seeded families need parents. Checking the parent tables' columns:
All shapes known. Writing the Wave A module:
Running the Wave A module (the structural sweep should pin the current good state):
Two fixes — the `%` escaping and the journal's numeric entry_number:
The matrix caught real shape differences. Checking the actual policy shapes:
`schema_rung_history` is the documented platform exception; the security family is user-keyed. Fixing the two matrix rows to the honest shapes:
Lowercase polcmd — fixing:
The document CHECK demands allocated numbers. Reading the rule:
The document needs `status='SENT'` (the allocation CHECK's arm). Fixing:
The teardown flush timed out on accumulated committed junk from the failed iterations. Cleaning the test DB:
A lock suspicion — the baseline run may still be alive on the same DB. Checking:
The baseline run is still going (65%) — my module's flush hit its locks (the exact P276 lesson). Waiting for it to finish:
Baseline done (its 6F/14E are the same concurrency artifacts — my module ran mid-baseline). Now the clean module run:
The journal demands its min-two-lines doctrine. Checking journal.line's shape + adding the lines:
Adding the two journal lines to the seed:
**Wave A GREEN (6/6).** Now Wave B — the card's current shape:
Writing the Wave B RED module — checking the existing dashboard test idiom:
Writing the Wave B RED module (copying the truth-test mock setup):
Fixing the mock idiom (no `require` in ESM):
RED confirmed. Implementing the card's GREEN:
Adding the basis callout + checking the type:
The schema carries the basis key. Running Wave B:
The client's still loading at assertion time — the query needs a tick. Making the rows async (`findByText`):
Still stuck loading — comparing with the working test's full METRICS shape:
My truncated METRICS misses required schema fields. Copying the full fixture:
4/5 — checking b5's failure detail:
The limit renders inside the combined line — fixing b5 to the substring match:
**Wave B GREEN (5/5).** Static gates on the touched files + starting the full runs:
Fixing the ruff + mypy findings:
All static gates clean. Starting the full vitest (no DB contention) + the corpus re-pin while pytest runs:
Now the full doc-surface re-pin:
While the finals run — the session docs + API guide addendum:
vitest is green (1377/1377). The pytest final again caught my own module re-run mid-flight (the same artifact). One clean run — nothing else touches the DB until it finishes:
The count is right but 2 real failures. Identifying them:
They pass standalone. Reading the actual failure lines from the run:
README's Backend row has a stale form. Fixing both remaining surfaces:
Corpus gates green. The final confirmation run — no DB access from me this time:
The root file is the index (the P275 state) — confirming + waiting for final3:
**4723/4723 GREEN — the full suite confirms!** Now the e2e:full (42nd mobile-nav proof):
Both servers up. Capturing the screenshots while the e2e runs:
All 5 screenshots valid. Waiting for the e2e to finish:
**e2e: 86/86 — the 42nd consecutive mobile-nav proof!** All gates confirmed. Committing and pushing:
## P277 Complete — pushed to `main` on GitHub (`a7153ee4..0ee7feff`)

Continuing from session 559's handoff: the re-audit verified every P276 remediation holds and found no new findings beyond the register — so this wave, **P277, "the app-role lane's full-family sweep + the rolling-sales card's display honesty"** (the plan: [docs/REMEDIATION_PLAN_2026-12-20_P277.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P277.md)), took the register's two actionable rows:

### The waves (TDD, RED-first; 6 backend + 5 web rows)
- **Wave A — the app-role lane's full-family sweep** (the P276 completion report's own next-wave candidate): the **structural matrix** — the 41-table FORCE RLS census **pinned** as a registration gate (a new tenant table without its policy refuses the count), every family table carrying a SELECT-scope policy (whatever its name — the `schema_rung_history` platform disclosure and the security family's user-keyed shapes are the documented exceptions), the `ledgersg_app` SELECT grant on every family table, and every `rls_select` policy keyed on a GUC basis (org or user — never a `USING (true)` relaxation). Plus the **seeded extension**: four more audit-critical families (`gst.settlement_allocation`, `banking.bank_transaction`, `journal.entry` — honouring the P243 min-two-lines doctrine in the seed — and `gst.peppol_transmission_log`), invisible outside the tenant window, visible inside it
- **Wave B — the rolling-sales card's display honesty** (report 7's LSG27-M09 display arm): the card names itself **"Rolling 12-month sales"** (never the statutory-sounding "GST Threshold"), carries the basis callout naming the IRAS calendar-year taxable-turnover test, and the SAFE member renders the information tone — the statutory monitor itself stays REGISTERED (a tax-owner ruling)

### Measured gates (all green)
pytest **4723/4723** (0 failed, 0 skipped) · vitest **1377/1377** (167 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · **e2e:full 86/86 (6.7m) — the 42nd consecutive mobile-nav no-Tailwind-v4-bug proof** · schema holds **v1.2.91** · census 48/157 · badge **6186**

Notable along the way: the lane's honest structural finds (policy names aren't uniform — the matrix pins shapes; PG17's `polcmd` is lowercase), the journal/document seeds honouring the schema's own integrity triggers, and the shared-DB concurrency lesson re-learned (the mid-run artifact class from P276 — the clean final runs are the truth).

### Docs & artifacts
CHANGELOG 3.101.0, AGENTS/CLAUDE/README/PAD/poster, both sandbox SKILLs, hostinger SKILL, docker runner + z-summary P277 row, DEPLOYMENT, **API guide P277 Addendum**, [session_560.md](/home/z/my-project/ledgersg/docs/session_560.md) + [completion report](/home/z/my-project/ledgersg/docs/P277_session560_completion_report.md), worklog entry, .env parity confirmed (the index + the 48-key backend file), and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p277-login.png), dashboard with the renamed card, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED** (next wave candidates): the statutory turnover monitor (calendar + prospective bases — a tax-owner ruling), the cohort/transaction-date ruling, the stored mixed-supply classification, the adjustment-posting workflow, retention/cascade, the coverage-rebuild batching at SCALE, the GitHub metadata rows, and your z-mirror rebuild (no feedback received yet — a fresh initdb lands v1.2.91 directly).
