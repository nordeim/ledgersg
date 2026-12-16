Workspace exists. Let me refresh it and check the current state.
Pulled the latest (session_470.md added). Let me set up the task plan and start reviewing the core documents.
The docs are large. Let me read the key sections strategically and check the actual codebase structure.
Good context so far: Django 6 + DRF backend (not FastAPI), Next.js 16 frontend, SQL-First philosophy, currently at P232. Let me review the recent session docs and remediation plans.
session_470.md documents the P232 wave (logged as session 469). Let me check session_469.md and the recent remediation plans to understand the numbering.
The convention is now clear: formal logs (session_N.md) pair with narratives (session_N+1.md). P232 is the last completed wave; mine is P233. Let me review the P232 plan, worklog head, and CHANGELOG head.
P232 context fully absorbed. Now let me verify the environment state (processes may have survived or died since the recycle).
Full environment survived the recycle (PG, Redis, :8000/:8001/:3000 all alive). Let me verify health and schema state.
Let me get the DB credentials from the backend config.
Census holds at 141/141 both DBs. Let me check how the rung script tracks versions.
The rung IS applied (my earlier query had a casing mismatch). Let me verify both DBs with the script's exact probe.
v1.2.74 rung verified on both DBs (EXPIRED constraint, named FK, trigger clause, census 141/141). Environment fully validated. Let me start the baseline pytest run detached (the established discipline) while I audit in parallel.
Baseline running (4061 expected, ~8 min). While it runs, let me map the P232 footprint for the fresh-eyes audit.
Now launching the two fresh-eyes read-only audit agents in parallel (the mandated pattern), while the baseline runs.
Both audits returned substantial findings. Let me check baseline progress, then validate the key findings at source myself (the operator-verification step).
**Baseline: pytest 4061/4061 GREEN (8:10).** Now validating MEDIUM-1 (the EXPIRED resurrection path) at source.
MEDIUM-1 confirmed at source. Let me verify the unique-constraint predicate and LOW-2 (degenerate segment).
LOW-2's boundary confirmed. Let me see the insert shape and the idempotence filter (LOW-3).
LOW-2/3/4 confirmed at source. Now LOW-5 (the viewer fixture attribution) and the MEDIUM-1 successor-collision claim.
MEDIUM-1 and LOW-5 fully verified. Now let me validate AUDIT-2's corpus drift findings at source.
The gates cover only pinned surfaces; AUDIT-2's drifts are the unpinned class. Now let me re-validate the three independent audit reports' remaining registered items.
Let me check what the outstanding-F5s gate already covers in file_return (M04's outstanding-payments piece).
The outstanding-F5s gate already exists. Let me clarify the session-log numbering convention before planning.
Convention clear: my formal log = session_471.md, wave = P233. Now let me scope the Docker work — review the four backend Docker files' current state.
Docker health already carries the P232 probe — I'll mirror it for the v1.2.75 rung. Now checking .env.example parity and remaining doc surfaces.
I have the complete picture. Now writing the P233 remediation plan.
Now let me examine the trigger clause and the service's notes-write shape to design the v1.2.75 rung correctly.
I have the full design. Let me check the corpus-pin test structure for the gate extension, then write the P233 plan.
Now writing the P233 remediation plan.
Plan saved. Now validating the plan's assumptions against the code — starting with `_rederive_f8_segment_if_stale` (a potential second Z2 instance) and the atomic-block callers of `_get_f8_for_declaration`.
Found a second Z2 instance: the rederive seam has the same off-by-one (500s the F5 filing). Let me verify the callers' atomic blocks for the Z4 lock fix.
All callers are inside atomic blocks — the lock is safe. Now let me study the P232 gate module patterns to mirror.
I have all the patterns. Now writing the Leg A gate modules — first the EXPIRED-terminality family.
Now the second gate module — the F8 segment/race/lock/trigger family. First verify generate_f5's signature.
Now the corpus-pins gate module. Let me capture the exact surface shapes to pin.
Now the B5 fix — re-pointing the P232 viewer fixture to a Bearer client. Let me check the returns-list route for the control row.
Now adding the a5b attributability control row next to the a6 test.
All Leg A gates written. Now verifying RED on the unfixed tree.
f3 (a control) unexpectedly failed. Let me examine why.
Test-design flaw: the idempotence filter (a7 contract) returns the existing F8 before the clamp case runs. Splitting f3 into two independent rows.
f6 passed for the wrong reason (my rewrite example broke the LIKE tail — needs the audit's shape), and a5b failed on the middleware's org authorization. Let me investigate the middleware check.
The membership lacks `accepted_at` (PENDING → middleware denies). Fixing the fixture to create an ACCEPTED membership, plus the f6 rewrite example.
RED verified: 14 RED + 6 controls across the gate family; the P232 route family stays green with the attributable fixture. Now Leg B — implementation. Starting with B1 (the EXPIRED terminality gate).
Now B2 (degenerate refusal) and B3 (race catch) in create_f8_final.
Now B3 (the race catch) — wrapping the create with a savepoint and re-read.
IntegrityError already imported. Now B2b (rederive clamp) and B4 (the declaration lock).
B1-B4 done. Now B6 — the v1.2.75 schema rung. Let me study the P232 rung section structure.
Now the schema edits — the §11e body, the rung section, the changelog, and the header bumps.
Now the P233 rung section (before the P232 rung) and the rung's trigger body.
The P232 rung's body still carries the LIKE form — on a fresh load it would execute AFTER my P233 rung and downgrade the trigger. Let me check the p228 identical-bodies invariant, then sync the P232 rung body.
The p228 invariant requires exactly 2 identical bodies — my third definition breaks it. Let me check the p228 allowlist structure, then restructure (the P233 rung owns the re-application; the P232 rung's duplicate retires).
The trigger-name gate pins exactly 2 sites. Removing the P232 rung's function+trigger pair (the re-application ownership moves to the P233 rung).
Now the VERSION CHANGELOG entry, header, and banner bumps.
Schema complete. Now the apply script — mirroring apply_p232_rung.py.
Now let me find the version gates that pin v1.2.74 (the version-gate sweep).
Writing and running the P233 version-gate sweep (1.2.74 → 1.2.75 assertion literals).
Sweep landed (37 files / 42 lines). Now applying the v1.2.75 rung to both live DBs.
The verify probe's quote-escaping is wrong (PG `''` = one quote). Fixing with a quote-free pattern.
Rung applied + verified on both DBs. Now the fresh-install proof on a scratch DB.
Fresh-install proven (literal clause present, census 141, EXPIRED check). Now updating the p228 invariant's docstring for the rung ownership move, then running the gates.
f7b trips on my own rung header quoting the old LIKE form (the p158 raw-scan lesson: comments must not carry scannable literals). Rewording.
Statutory family fully GREEN (20/20). Only the corpus pins remain RED (awaiting the bump — by design). Starting the fallout run detached.
While the fallout runs (~8 min), let me add the Docker health probe for v1.2.75 (the P232 precedent).
Adding the P233 probe to check_docker_health.py with a fake dispatch arm for both rung probes.
Self-test passes with the new probe. While the fallout runs, let me update the API guide (new typed codes) — checking its P232 section first.
Updating the API guide — the create-f8 section and the version header.
API guide updated. Checking fallout run progress.
17 failed / 4064 passed (4081 total = 4061 + 20 new ✓). 15 are the expected corpus-bump family; p158 (schema format) and p160 (lint) need investigation. Let me check those.
The p158 raw-scan parity — my new comments carry apostrophes (the documented P232 lesson). Let me find and remove them.
The RS-AT literals sit at 4320/7742 — my §11e comments (before both) and rung header (before 7742) break the pairing. Rewriting all my added comments apostrophe-free (the P232 doctrine).
p158 restored. Now the lint hygiene pass on my touched files.
Lint clean; only the corpus pins remain. Now mypy on the touched service, then the corpus bump script.
Mypy clean. Let me examine the exact corpus-gate assertions to craft the bump correctly.
The tests mypy is a shrink-only ratchet at 3441 — my new files must add zero findings. Let me enumerate and fix all of them.
Now the e4 Optional guards.
All hygiene gates pass. Now the corpus bump script — first capturing the exact current surface texts.
Now writing the P233 corpus bump script.
The CHANGELOG 3.99.66 entry must land first (the version cells pin to it). Writing it now.
Now running the corpus bump.
The setup SKILL wasn't in the COUNT_SURFACES list. Fixing all residual drift with a follow-up sweep.
All corpus gates green. Now the Z9 note-up on the p232 bump script (the historical-artifact annotation).
Now the disciplined final full pytest matrix.
Final matrix running. While it runs, let me prepare the screenshot capture (mirroring the session-469 pattern).
Capture script ready. Checking the final matrix progress.
One residual — the poster's meta description. Fixing.
**Final pytest: 4081/4081 GREEN.** Now the frontend matrix (vitest + tsc + eslint).
Frontend matrix green (vitest 1314/1314, tsc 0, eslint 0). Restarting the backend daemons on the remediated code.
Both daemons healthy. Now e2e:full — checking the canonical invocation env first.
75 passed + 1 skipped ≠ 86 expected. Investigating.
14 e2e failures — investigating whether they're my wave's fallout or environmental.
Environmental: the specs read the dev-server log at `/tmp/backend.log` — my restart redirected it. Restarting with the canonical log path.
Residual state from triple e2e runs — the substrate needs the canonical reset. Finding it.
The reset's GC step failed. Investigating whether this is my fallout.
The root error is masked by the finally block. Let me get the underlying failure.
The GC disables that trigger first — my repro skipped it. Re-running with the disable to find the real failure.
The real root cause: a journal ENTRY deletion trigger the GC doesn't disable. Let me check its definition and history.
The no-delete trigger dates to P119 and my wave never touched it. Let me verify the GC's history — when did it last work?
Let me determine whether this GC failure predates P233 — checking how rls_smoke and recent sessions handled probe cleanup.
Root cause established: the GC's surgical disable list predates P119's entry-level no-delete trigger — a pre-existing latent tooling defect (the 28 accumulated probe orgs prove no recent GC run). Fixing the GC's disable pair.
GC fixed and proven live (28 orgs collected, 0 remaining). Now the full substrate reset, then the clean e2e run.
The demo book has drifted (32 docs vs canonical 12 — accumulated e2e filings). Checking the SKILL's recovery path.
73 accumulated returns in the demo org — three e2e runs' residue. The clean path: the full dev-DB rebuild (the SKILL's recovery path), which also re-proves v1.2.75 fresh-load. Checking the §9 sequence.
Executing the recovery: full dev-DB reload at v1.2.75 + re-bootstrap.
A second pre-existing latent defect (since P129): the reset gate's profile spec was never updated for the bootstrap's address mint. Aligning it.
**RESET OK** — the canonical world restored. Restarting :8001 and running the clean e2e:full.
Different specs fail on different runs — state accumulation between my runs. Let me reset the substrate again and examine the credit-notes failure shape before the clean run.
Let me probe the fixture's API calls manually to find the failing one.
Invoice creation works manually. Testing the approve step (the fixture's next check).
The P129 gate refuses: the contact lacks the address. Checking the marker contact's actual fields.
The contact was created WITHOUT the address despite the payload carrying it — a serializer field-drop. Checking ContactCreateSerializer.
The view passes validated_data through. Testing the contact creation directly.
The marker trio was minted at 21:35 — before my e2e runs. Finding which spec mints E2E-P45-ORIGINAL without the address.
Third latent defect found: the reset's find-or-create mints the P45 marker WITHOUT the address the spec's P129 shape requires — a fresh-host landmine. Checking the P41 marker's payload too.
Fixing the reset's marker minting — the P45 marker gains the spec's own P129 payload (address), with an idempotent restore for existing rows.
Now the full recovery again (clean reload + bootstrap + reset with the fixed marker minting), then the single clean e2e run.
**e2e: 85 passed + 1 skipped (the documented conditional) = 86/86.** Verifying the mobile-nav family specifically.
mobile-nav 17/17 — the 24th consecutive proof. Now rls_smoke.
The :8001 log filename isn't in the smoke's candidate list. Restarting with a canonical name.
**rls_smoke 17/17.** Full matrix green. Now the session-471 screenshots.
All 11 shots captured (the reports/trial-balance pair identical by design — the documented default-tab shape). Now the scripts lint gate + full corpus re-verification.
All gates green. Verifying the .env.example parity and the Docker deployment pointers.
The .env.example parity holds (unchanged, zero new vars). One attribution residue on the README's line-112 row — re-aiming its leading attribution.
Now the final documentation: worklog, session log, and the plan's execution record.
Now the formal session log (session_471.md).
Now appending the execution record to the P233 plan.
All docs landed. Running the final full pytest matrix (post-all-edits) to certify 4081/4081.
While the final run progresses, verifying the Docker set (the health script compile + the compose shape).
**FINAL: pytest 4081/4081 GREEN.** The full matrix is certified. Now the commit and push — reading the SSH wrapper instructions.
The shim is ready. Staging the operator key and running the dry-run.
Dry-run passed — the key authenticates. Now the commit.
**Push succeeded — remote verified at `2b621f62`.** Shredding the operator key per the runbook.
**P233 — the terminality-and-truth wave — is complete and pushed to main (`2b621f62`, remote verified via the SSH wrapper, key shredded).**

**What the fresh-eyes audit found:** the P232 EXPIRED tombstone was resurrectable via force-recompute (the wave's Medium), plus five Lows (the F8 degenerate-segment 500s on two seams, the create race, the declaration-gate TOCTOU, the unattributable viewer pin, the trigger's LIKE wildcard escape) and six stale corpus surfaces.

**What was fixed (TDD, 20 gate rows — 14 RED first; schema rung v1.2.75 on both DBs, fresh-install-proven):** the terminality gate, the typed `f8_degenerate_segment` refusal, the race-returns-the-winner, the row lock, the literal-prefix trigger, the Bearer-minted viewer pin, and the p233 corpus-pins gate that kills the drift class. The substrate recovery also surfaced and closed **three pre-existing latent tooling defects** (the GC's pre-P119 trigger list, the reset gate's pre-P129 profile spec, the address-less marker mint — a fresh-host landmine), re-proven end-to-end with **RESET OK**.

**Final matrix:** pytest **4081/4081** ×2 · vitest 1314 · tsc/eslint/ruff 0 · e2e **86/86** (mobile-nav 17/17 — the **24th** consecutive proof, no Tailwind v4 bug) · rls_smoke 17/17 · census 42/141 · badge **5481** · screenshots 2794-2803.

Key documents: [P233 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-16_P233.md) · [session_471](/home/z/my-project/ledgersg/docs/session_471.md) · [CHANGELOG 3.99.66](/home/z/my-project/ledgersg/CHANGELOG.md) · [worklog](/home/z/my-project/ledgersg/worklog.md)

**Next:** the M04 deeper pieces (exact-box compute, cross-cancellation supplies), M05 payment reconciliation, M06 UEN verification, M07 governance defaults — each its own rung+ADR wave.
