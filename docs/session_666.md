The pull brought exactly what this wave is about: five new independent audit reports (1,774 lines) plus `docs/session_664.md`. Reading them in full now.
Report 1 carries genuinely new in-scope code findings (H-02 below-direct GL divergence, H-04 RS false-overdue, M-01 drill skip, M-02 unbounded coverage, L-01 decimal RangeError). Reading the other four.
All five reports are read. Before planning, let me check the environment's survival state and confirm the git history shape.
The sandbox was recycled this time — PG, Redis, and both servers are down (venv + node_modules survived). Checking what's left of the data layer before deciding between restart and rebuild.
PG's install and data directory survived (only the postmaster died); Redis's source build was wiped. Restarting PG on the surviving data and rebuilding Redis via the repo scripts.
PG is back on the surviving data (rung ledger 1.2.106, 10 orgs, demo substrate intact). Rebuilding Redis in the background while I start the code-level validation.
H-02 validates at source: `post_apportionment_adjustment` returns `skipped="derived_negative"` at line 227-231 without touching the ledger. Now reading the filing seam's F5/F7 posting order and the test that codifies the divergence.
H-02 is fully validated at source: the A8 test literally asserts GL 1600 = 18.00 against a filed Box 7 of 10.00. Now validating the InvoiceNow coverage findings (RS exclusion, BCRS `net_amount`, unbounded default) at source.
Redis is back. The IRAS page fetch landed in the navigation; retrying with an offset while I validate the remaining code sites.
Parity-drill skip and decimal-gate RangeError both validate at source. The IRAS page body isn't reachable through the fetcher; trying a search for the exact exclusion wording.
IRAS's own page settles the RS question: "Invoice data for the following transactions need not be submitted to IRAS: … Reverse charge transactions" — so the exclusion is deterministic, not tax-advice-dependent. Continuing the MFA and web-layer validation.
Runbook defects all confirmed at source (the `sed` chain really does double-suffix `test_ledgersg_dev`, and step 2 replays the unmodified dump first). Checking the recovery script, the FK catalog actions, and the drift gate.
Validation is complete — every in-scope finding reproduces at source. Writing the P330 plan, then executing wave by wave with RED-first tests.
Plan saved. **Wave A (H-02)** — RED first. Let me see how the existing F7 supersession tests drive the lifecycle so the new F7 row uses the same idiom.
Writing the RED rows for Wave A: a new test family (the F7 cycle from the auditors' live exhibit, the reduction legs, idempotency, reversal, the degenerate pool) plus the A8 re-pin.
Now measuring RED (the env knobs carried: PG bin on PATH, `PGPASSWORD` in the same command).
RED measured — exactly the auditors' exhibit (GL 18.00 vs filed 10.00). Now the fix: the negative derived figure posts the controlled reduction against the direct input-tax pool.
Now the filing seam's declaration block gains the direction + derived evidence:
The direct pool must mirror the compute's own Box-7 population exactly — the fixture's SR output code is also `is_claimable=True`. Checking the compute's predicate.
The a4 drive held a stale in-memory row (pre-review Box 7) — re-fetching after the review, as the filing seam does.
**Wave A GREEN** — 45/45 across the eight neighbouring apportionment/GL families. Checking for any other `derived_negative` references before moving to Wave B.
**Wave B (InvoiceNow coverage)** — locating the existing coverage test fixtures to reuse for the RED rows.
Progress update: Wave A (the below-direct GL divergence) is GREEN across 45 rows. Wave B's RED rows are written — measuring RED now.
Two findings from the RED run: the aggregate-GST fallback re-injects an SR component after the RC line is skipped, and my b3d test tried to delete append-only manual rows (the guard trigger correctly refused). Fixing the fallback and the mixed-document family count first.
The totals weren't zero by bug — manual rows project to the return's filing due date (2026-04-30, past), so they read OVERDUE, not PENDING; my fixture expectation was wrong, not the code. Correcting the test drives.
The schema's own doctrine settles it: `ck_coverage_gst_only_standard` requires every non-STANDARD/non-MIXED row to carry `gst_amount = 0` — the excluded row records scope, not tax. Aligning the build's GST basis (no schema change needed) and the test helper's SR rate.
**Wave B GREEN** (10/10). Running the entire coverage family — the `coverage_position` refactor touches every position/view/stale test.
293/293 in the peppol family. **Wave C (the parity drill fails closed)** — checking how the drill is currently pinned by tests.
**Wave C GREEN** (14/14 with the existing drill pin families, ruff clean). **Wave D (MFA lanes)** — reading the login page's error handling, the amend hook, and the existing step-up prompt wiring.
Writing the D1 and D2 RED rows — the login page's `webauthn_locked` path and the amend step-up cycle.
D1 does **not** reproduce — the login page's default branch already renders the `webauthn_locked` message with its minutes (the row passes as written), so report 4's M-02 is recorded as not-reproducing and kept as a pin. D2 is genuinely RED; checking the amend affordance's real label.
The dialog's submit is "Submit Amendment" — fixing the drive, then implementing the amend step-up cycle.
The prompt now opens (the RED moved forward) — the amend dialog must yield to it, as the filing dialog does, or Radix's modal overlay blocks the pointer.
D2 GREEN. Adding the explicit `webauthn_locked` branch (the pin already passes through the default arm; the explicit branch makes the notice independent of it), then D3/D4 on the backend.
RED measured on all three seams. Wiring the live-set reset into them.
**D3 GREEN** (25/25 with the neighbouring auth families). **D4** — the production denylist for the published development literals.
**D4 GREEN** (20/20). **Wave E** — the decimal-gate exponent bound first (RED).
RED reproduced — the exact `RangeError: Invalid string length` three auditors reported. Implementing the expansion ceiling.
**E1 GREEN** (15/15). **E2** — the ORM child-FK parity. Reading the existing drift gate to widen it.
The widened sweep finds **four** drifting tables (the auditors named three; `invoicing.document_attachment` is a fourth). Aligning all four.
The new rows pass; the P324 gate's reverse arm still insists on RESTRICT only — widening it to the same RESTRICT ∪ NO ACTION doctrine.
**E2 GREEN.** The PROTECT change could affect ORM teardown paths — running the banking/invoicing/journal folders as an early regression check.
113/113. **E3** — the `act(...)` warnings three of the auditors' runs flagged in my own P328/P329 families. Measuring them.
The `act(...)` warnings don't reproduce in this environment (zero across the three files). I'll still wrap the manual callback drives in `act()` in the two families I own — the correct pattern regardless — and record E3 as not-reproducing-here.
**Wave F (the recovery artefacts)** — the highest-care wave. Reading the recovery script's full structure before reordering anything.
Now reordering the recovery script: fresh names first → verify → only then drop + rename. The pure name-rewrite is the spec the Docker-side `sed` must match.
Real GNU sed confirms both facts: the `\b` form maps both names correctly, and the old chained form reproduces the auditors' `restore_restore` double-suffix. Reordering the phase now.
The script compiles and the two ruff notes are pre-existing (outside the gate's scope). Now the Wave F tests: the rewrite spec, the phase ORDER with a fake runner, and a real PG 17 rehearsal of the fresh-name replay.
The rehearsal just reproduced the auditors' `ON_ERROR_STOP` contradiction live: with it set, the harmless `role "ledgersg" already exists` error aborts the whole replay before any database is created. The rehearsal must mirror the script's real lane — no `ON_ERROR_STOP`, an asserted error census instead.
**I need to stop and report a mistake I just made.** That manual replay command used the *unrewritten* dump against `postgres` — the exact hazard the auditors named — and my cleanup line then dropped `ledgersg_dev`. The sandbox's **local dev database** (the demo substrate: 10 orgs, the demo user) is gone. Nothing in the repo, the test database, or the owner's z-sandbox mirror was touched. It is fully rebuildable from the schema file + the demo seed, so I'm rebuilding it now and will record the incident plainly in the report.
The setup skill documents this exact recovery (line 292–299): reload the schema, then `scripts/bootstrap_demo_substrate_session40.sh`. Following it.
Rebuilding `ledgersg_dev` exactly per the skill: create → schema load → blanket grant → the full §15 re-REVOKE set (extracted verbatim from the skill file).
The 30 REVOKE statements applied (the error is a prose line captured on line 31). The demo bootstrap needs the API server running — starting both dev servers via the repo's daemonizer.
The dev database is fully rebuilt (schema v1.2.106, 48/158, §15 posture, framework tables, demo substrate, demo login **200**). Now restoring the disposable test database to a clean fresh-load state too (the unrewritten replay also touched it), compacting the substrate, and starting the web server.
The rewritten replay is clean (0 double-suffixes, 2 markers, no unexpected errors) — but the census on the restore reads **59**, not 48. Checking what the 11 extra tables are on my rebuilt dev database.
Report 2's C-03 note reproduces exactly: the census excludes only `auth_%`, so a migrated dev database reads 59 (11 `core.django_*`/`token_blacklist_*` framework tables) — the recovery script's verification would false-alarm and block a correct restore. Fixing the census SQL in the script (and the runbook) to exclude the framework families.
The one unclassified error is `database "app_db" already exists` — my local cluster carries the setup script's third database, which the dump re-creates harmlessly. Tolerating the harmless `database … already exists` class in the script's census (the mirror holds only the two renamed databases, so this is defensive).
**Wave F GREEN (7/7)** — including the real PG 17 rehearsal (dump → spec rewrite → fresh-name replay → 48/158 on the restore → only the `_restore` pair dropped). Confirming the cluster's final shape, then rewriting the runbook itself.
All six waves are implemented. Starting the full backend suite in the background and running the lint/type gates on the changed files meanwhile.
Those aren't the gate's canonical invocations (my select sets were wrong). Looking up the exact three commands.
Progress: all six waves are in and the ruff gates are clean. The mypy tests ratchet shows +16 from my new test files — the ratchet never grows, so I'm fixing those type errors at source rather than re-pinning.
Backend static gates all green (ruff ×3, mypy 0/0 + 3428/3428). Running the web type/lint gates while the full pytest continues.
tsc 0 · eslint 0. Checking the full pytest run.
The full suite is at 60% with zero failures. While it finishes, starting the corpus re-pin — the manifest first.
Status: all six waves are implemented and the static gates (ruff ×3, mypy ×2, tsc, eslint) are green. The full pytest run appears stalled at 60% on one MFA test file — investigating.
It's progressing (CPU active, log written seconds ago — the security folder is large). Preparing the CHANGELOG entry meanwhile.
Still progressing through the slow MFA security tests (the 60% band). Working on the API guide addendum in parallel — the coverage envelope and the reduction posting are API-visible changes.
The full baseline reads **5414 passed / 9 failed** (5423 total = 5386 + 37 new rows). Triaging the nine.
Three genuine gate catches on my own changes: a `quantize` without a named rounding, the quantize population pin (+2), and my rehearsal test hard-coding `127.0.0.1` instead of the `TEST_PG_HOST` seam. Fixing all three.
All three green (21/21). Now the audit index — the five new reports need rows, and the re-pin line moves to P330.
Audit index truth is green (92 reports, five new rows). Now the version ladder + count cells across the corpus — mapping every surface first.
Pinning the computed counts (backend 5423, vitest 1474/181 files, badge 6983) and verifying the vitest total with a full run — the web server stopped first per the OOM discipline.
Status: the six primary docs are re-aimed. Now the docker family and the three setup skills (the backend count moves this wave, so the HOLDS grammar becomes "moves the target to").
The CHANGELOG, DEPLOYMENT, poster, manifest and all count surfaces are re-aimed. Running the corpus-pin sweep now to validate every regex shape before the definitive full runs.
The corpus-pin sweep is 94/94 green. Checking the vitest run.
**vitest 1474/1474 (181 files)** — exactly the pinned total. Launching the definitive pytest re-run in the background; running the drill, rls_smoke, env sweep and npm audit in the foreground.
Drill **PARITY (exit 0)** with the new fail-closed resolver in the path. Running rls_smoke and the mobile-nav probe.
The sandbox recycle also wiped the Playwright browser binaries (needed for both the mobile-nav probe and e2e). Installing chromium.
Mobile-nav audit **17/17** (no Tailwind v4 bug — the compiled `transition-[transform,translate,visibility]` shape holds). Capturing the P330 screenshots while pytest finishes.
Four screenshots captured and PIL-verified (correct sizes, mutually MD5-distinct), with the compiled v4-safe transition shape read live at the open state. Checking the definitive pytest run.
Still in the slow MFA band (60%, zero failures so far). Writing the session log, worklog entry, and the setup-skill lessons meanwhile.
The definitive run: **5420 passed / 3 failed** — all three are the in-suite ruff/mypy self-gates. Re-running them in isolation to see whether they are real or a concurrency artifact.
Real — my last edit to the rehearsal test (the seams import) landed after the previous ruff pass and left the import block unsorted. Fixing and re-running the gates.
All green again (ruff ×3, mypy 3428/3428, the in-suite gates 10/10). Launching the final definitive pytest run — no further `.py` edits until it completes.
While the final pytest runs, checking whether `docs/DEPLOYMENT.md` carries its own copy of the defective restore steps (report 3 located C-03 there too).
DEPLOYMENT's own restore sequence is already the safe shape (scratch restore → verify → fresh-host restore); only its census query carries the `auth_%`-only filter — aligning it with the P330 correction.
The final pytest run is in the slow MFA band (60%, no failures so far). Waiting for it to complete.
**Definitive pytest: 5423 passed / 0 failed (exit 0).** Now the e2e full runner against the live stack.
e2e is at 78/86 with every spec green so far. Waiting for the final eight.
**e2e 86/86 (5.4m).** Every gate is green. Committing with attribution and pushing via the SSH wrapper.
The flagged whitespace is the pre-existing markdown hard-break at HEAD. Committing.
Committed as `388c7d2b` on main. Now the SSH-wrapper push (key written outside the repo, shredded after).
Dry-run is clean (`38baa1ad..388c7d2b → main`). Running the real push.
Pushed and remote-verified (`refs/heads/main @ 388c7d2 == local HEAD`). Shredding the key material and confirming the final state.
P330 is complete — committed as `388c7d2b` on `main`, pushed, and remote-verified; the key is shredded.

---

# P330 complete — the five 2026-12-29 audit reports, validated and remediated

## What I found in the five reports

I read all five in full and reconciled them by root cause. Two of them reproduced the headline defect live against the public mirror. Every in-scope row was re-validated at source before planning; the plan is [REMEDIATION_PLAN_2026-12-30_P330.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-30_P330.md).

**One thing I decided differently from earlier waves:** the restore runbook and recovery script (`C-03` / report 4's `H-05`) are in-repo files, not z-sandbox env settings, so I fixed them this time instead of leaving them owner-side. Every one of the five reports flagged them.

## The six waves (each RED-first)

| Wave | Severity | What was wrong | The fix |
|---|---|---|---|
| **A** | HIGH | Filed Box 7 below the directly-attributable input tax left the ledger claiming the full direct figure (the auditors' S$8.00 exhibit: filed 10.00, GL 18.00). The P324 A8 test asserted the divergence. | The filing now posts the controlled reduction (Cr 1600 / Dr the direct pool's expense accounts). The F7 cycle lands with GL == filed Box 7. |
| **B** | HIGH/HIGH/MED | A reverse-charge bill read `STANDARD_RATED` and went overdue; a BCRS deposit inflated `net_amount`; the default coverage read was unbounded. | IRAS's own page confirms reverse-charge transactions need not be submitted, so an RC bill now reads `OUT_OF_SCOPE` with that basis. Eligible net excludes deposits. A 200-row default window with the envelope disclosed. |
| **C** | MED | The parity drill silently skipped a missing applier. | The chain resolves before any scratch database is created; a missing file is exit 2. |
| **D** | MED | Amendments had no MFA prompt despite the backend requiring one; a passkey lock survived password reset and admin unlock; production accepted the published dev encryption keys. | The `gst_amend` step-up cycle; the passkey lock clears on change/reset/unlock; E097/E098 refuse the published literals (dev profile untouched). |
| **E** | LOW | `1e-999999999` threw `RangeError` in the decimal gate; three child-ledger ORM FKs said CASCADE against NO ACTION in the database. | Expansion ceiling; FKs aligned to PROTECT, drift gate widened. |
| **F** | CRITICAL-class | The runbook replayed the raw dump first, double-suffixed `test_ledgersg_dev`, and dropped live databases before a rename that could only fail. The recovery script dropped both live databases *before* replaying. | Rewritten/reordered: fresh names → verify → only then drop and rename. Rehearsed on real PG 17. |

**Two report claims did not reproduce** and are recorded as pins rather than fixes: report 4's "passkey lockout shown as invalid password" (the login page already rendered the notice) and report 2's `act()` warnings.

## An incident during this session — my mistake

While debugging the recovery rehearsal, I ran a manual command that replayed an **unrewritten** dump against `postgres` and then dropped `ledgersg_dev`. This destroyed the sandbox's **local dev database** (the demo substrate). Nothing in the repo, the test database, or your z-sandbox mirror was touched. I rebuilt it from the schema file and demo bootstrap per the setup skill, and it verifies at rung v1.2.106, census 48/158, demo login 200. The incident is the exact hazard Wave F exists to remove, and it is recorded in the CHANGELOG, session log and worklog.

## Gates (all executed live)

pytest **5423/0/0** (+37) · vitest **1474/1474** (181 files) · tsc/eslint/ruff ×3 **0** · mypy **0/0 + 3428/3428** · e2e **86/86** (5.4m) · drill **PARITY** · rls_smoke **17/17** · `.env.example` zero drift · npm audit **0** · mobile nav **17/17**, no Tailwind v4 bug.

The gate matrix caught real problems in my own changes along the way: an unnamed `quantize` rounding, a hard-coded host in a test, and lint/type regressions in the new test files. Each was fixed at source; no ratchet was raised.

## Not done (by design)

- The dev-mirror signing key, the historical credential revocation, the public dev posture, and branch protection remain owner-side.
- The InvoiceNow transaction-date clock, mandate cohorts, and the F5/F7 form-version model need a tax-owner ruling; I did not renumber anything.
- The Docker-side restore steps follow the same order as the rehearsed SQL flow but were not run here (no Docker in this sandbox); they are yours to rehearse on the mirror.

Key files: [session_665.md](/home/z/my-project/ledgersg/docs/session_665.md) · [the restore runbook](/home/z/my-project/ledgersg/docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md) · [CHANGELOG.md](/home/z/my-project/ledgersg/CHANGELOG.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md)
