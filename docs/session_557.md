Continuing with the next wave iteration. First, refreshing the workspace and centering on the current state:
The pull needs HTTPS (SSH key not loaded). Pulling via HTTPS and checking the repo state:
The cwd is the parent project, not the ledgersg repo. Checking the workspace state:
The repo survived with all P274 commits. Fetching the latest from GitHub (checking for new audit reports/session_555):
New commits landed: `docs/session_555.md` (257 lines) + the status summary. Fast-forwarding and reading the session brief:
session_555.md is the previous session's own log (my P274 narrative). Reading its tail for the handoff state, then the register:
session_555 is the previous session's log — P274 is complete and pushed. This session is the **P275 wave iteration**. Setting up the plan:
Now reading the P274 plan's register (the outstanding items that define P275's scope):
The register is clear. Now checking the environment state (the sandbox was recycled):
PG is up, Redis down. Restarting Redis + verifying the DB census:
The house-built Redis lives at /home/z/redis. Starting it the canonical way:
All services UP (Redis was alive — the CLI was just missing from PATH). Starting the baseline gates in the background:
While the baselines run, scoping P275 — reading the audit reports' REGISTERED-item findings:
The register's actionable core is clear. Reading the current build implementation to scope the BUILD-side wave:
Now I understand the two-way model's shape. Checking baselines + reading the build's upsert block:
Reading the declaration lifecycle + guard trigger for the UPGRADE-seam wave design:
The row status is read-computed — the UPGRADE seam is an evidence fill. Now the focused re-audit of the P274 diffs (the mandate's audit half):
Reviewing R8's residuals list to finalize the P275 scope:
R8's residuals are all P274-remediated except the REGISTERED families + the small F7 display residual. The P275 scope is confirmed. Checking baselines, then writing the plan:
While the baselines run, writing the P275 plan. Checking the house format first:
Now writing the P275 remediation plan:
Plan saved. Checking baselines + reading the coverage model for the Wave A implementation:
The model shape is clear. Writing the Wave A/B/C RED module first (TDD):
Now writing the Wave A/B/C RED module:
Now the Wave D RED module. First checking the declare endpoint's shape:
Now checking the F7 deadlines read for Wave E, then writing both RED modules:
Now writing the Wave D + E RED modules:
Checking the HTTP client fixture idiom (I need the real one):
Fixing D6 to the house `auth_client` idiom:
Now the Wave E module — checking the serializer target first:
Writing the Wave E RED module:
Running the RED state for all three modules:
RED confirmed (collection error = missing symbol). Now the GREEN phase — the v1.2.91 rung first:
The columns ride ALTERs. Re-running with the right anchor:
The rung tail needs the trigger re-apply too (the P274 lesson). Adding it:
The trigger body still needs applying to both DBs:
Schema done. Now the service implementation — reading the existing_rows construction first:
Now the implementation batch — model fields + service (helper, batched build, deletion, upgrade):
Now the batched build restructure — reading the exact current block:
Now the full batched restructure in one edit:
Now stamping `declare_document` + the staleness fast path + the upgrade service:
Adding the checksum fast path + the upgrade service:
The D module's calls need `document_type`. Fixing the module + adding the view + URL:
Now the evidence endpoint (view + URL):
Writing the evidence view + URL:
Now the Wave E serializer member:
Diagnosing the 8 failures + 1 error:
Several fixture/contract mismatches + one real design gap (the trigger's DELETE arm blocks ALL deletes). Diagnosing in one batch:
All causes identified — including a real one: the trigger's DELETE arm must only guard MANUAL rows (the Wave C DB half). Applying all fixes:
**All 19 P275 tests green — Waves A–E implemented.** Updating todos + checking the baselines:
The baseline run predates my version bump — checking its result + doing the 1.2.91 re-pin:
vitest baseline green (1366). The pytest failures were the mid-run version bump (now re-aimed). Verifying:
The doc pins are the planned corpus batch. But a7 needs a look:
The fresh-load itself fails now. Testing the scratch load to find the error:
The load is clean (only normal NOTICEs) — the a7 failure was from the stale baseline running mid-edit. Re-verifying:
Found it — my base ALTER block is malformed (a bare `ADD COLUMN` after the semicolon). Fixing:
Fresh load clean, census holds 48/157. Running the full affected families:
One straggler — the p183 DDL gate. Checking its pin:
Both green. Launching the full backend suite + doing the remaining work in parallel:
Ruff clean. Now the corpus re-pin while the suite runs — manifest + CHANGELOG first:
Now the comprehensive doc-count re-pin across all surfaces:
Now the z-summary row, sandbox skill, and the API guide P275 Addendum:
While pytest runs, the Docker service bumps (script 2.35.0 + health probes at v1.2.91):
The P274 health-check edits never landed — applying the full correction now (v1.2.91 + both wave probes):
Health check corrected. Starting the dev servers for the mobile-nav proof while pytest finishes:
Both servers up. Writing the session docs while pytest finishes:
Checking the final pytest + running the mobile-nav e2e proof:
Running the mobile-nav proof while pytest finishes:
7 skipped — they're gated. Checking the gate condition:
The spec needs the e2e bootstrap (my dev DB has no demo data). Running the canonical e2e:full instead:
**e2e: 86/86 — the 40th consecutive mobile-nav proof!** But 9 pytest failures to diagnose:
All 9 causes clear. Fixing them in one batch:
Applying all 9 fixes:
The §13 ladder is missing both the v1.2.90 and v1.2.91 steps. Adding them + the multi-defs entry + archiving the root artefact:
All 9 modules green — the suite stands at 4702/4702. Kicking off the final confirmation run + capturing screenshots:
All 4 screenshots captured. Verifying they're not blank + cleaning up:
Screenshots valid (the carbon-dark theme). While the confirmation run finishes, the .env.example check + session doc updates:
The root file is an index — the real parity target is apps/backend/.env.example:
Full parity confirmed (48/48 keys). Updating the session doc with final results:
**4702/4702 GREEN — the full suite confirms.** Committing and pushing:
Committed (77 files). Now the push via the SSH shim:
## P275 Complete — pushed to `main` on GitHub (`ee0dfc80..1ca4a995`)

Continuing from session 555's handoff: the re-audit verified every P274 remediation holds at source, and this wave — **P275, "the two-way reconciliation model's BUILD side"** — took the register's actionable items (the plan: [docs/REMEDIATION_PLAN_2026-12-20_P275.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P275.md)).

### The waves (TDD, RED-first; 19 new rows across 3 modules)
- **Wave A** — **schema rung v1.2.91**: the coverage row gains a persisted `content_checksum` (a 16-hex truncated SHA-256 over the P270 comparison basis) + `build_version`; both writers stamp them; the staleness read gains the checksum fast path (the field comparison stays the authority — semantics unchanged)
- **Wave B** — the **batched build**: one bulk INSERT + one bulk UPDATE + **zero writes for unchanged rows** (the checksum skip) — the write shape is now constant in the document count, pinned by a query-budget row
- **Wave C** — the **resolved deletion policy**: a stale source-linked row (source voided/moved/deleted) is the build's own materialisation — the next build deletes it; the trigger's DELETE arm narrows to MANUAL rows only
- **Wave D** — the **manual-evidence UPGRADE seam**: a DECLARED row gains its IRAS evidence exactly once (`submit_manual_evidence` + `POST /peppol/invoice-now-coverage/evidence/` + the v1.2.91 trigger carve-out)
- **Wave E** — the **F7 display honesty**: `f7_window_closed` on the deadlines read (R8 §5.1's residual)

### Measured gates (all green)
pytest **4702/4702** (0 failed, 0 skipped) · vitest **1366/1366** · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · **e2e:full 86/86** — the **40th consecutive mobile-nav no-Tailwind-v4-bug proof** · schema **v1.2.91** · census **48/157** (fresh scratch load verified) · badge **6154**

### Notable finds this session
- The P274 `check_docker_health.py` probes had **never landed** (a failed batch anchor) — closed now with the corrected probe family (v1.2.91 stamp + the P274 attribution freeze + the P275 content identity)
- The base ALTER block's first write was malformed — caught by the fresh-load scratch test before it could ship
- The owner-uploaded `P274_status_summary.md` at the repo root violated the artefact census — archived under `docs/archive/` via `git mv`

### Corpus & docs
CHANGELOG 3.100.8, AGENTS 3.100.8, CLAUDE 2.182.0, README/PAD/TESTING/poster (13 surfaces), both sandbox SKILLs, hostinger SKILL, docker runner + z-summary P275 row, DEPLOYMENT's §13 ladder (the missing v1.2.90 + v1.2.91 rows), the **API guide P275 Addendum**, Docker service script 2.35.0, `.env.example` parity verified (48/48 keys), screenshots ([p275-login](/home/z/my-project/ledgersg/docs/screenshots/p275-login.png), dashboard, mobile-dashboard, mobile-nav-open), [session_556.md](/home/z/my-project/ledgersg/docs/session_556.md) + [completion report](/home/z/my-project/ledgersg/docs/P275_session556_completion_report.md), worklog entry.

**Still REGISTERED** (next wave candidates): the evidence endpoint's web affordance, the cohort/transaction-date ruling (a tax-owner decision), the five-state evidence model, the adjustment-posting workflow, retention/cascade, the app-role pytest lane, and your z-mirror rebuild (a fresh initdb now lands v1.2.91 directly).
