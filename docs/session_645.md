The local workspace has been reset — the ledgersg repo is gone. Cloning fresh per instructions:
The workspace was reset: the repo needed a fresh clone (done), and the old PG data dir is damaged beyond recovery (missing `pg_notify` etc). The PG binaries work, so I'm rebuilding the cluster fresh via the repo's own setup scripts. Checking them first:
While the baseline suite runs, let me validate the remaining audit findings against the codebase — the vitest unawaited effect (M-02), the psql test portability (M-03), and the mirror-env commits' other changes:
While the definitive baseline runs, writing the validated P318 plan:
Key validation: the RESTRICT-family precedent already exists — `retained_asset`, `settlement_allocation`, `gst_return`, `invoice_document` all carry `on_delete=models.PROTECT` (the P282 "ORM RESTRICT mirror" convention), while `threshold_snapshot`, `bank_transaction` (via the shared `TenantModel` base) and `journal_entry` still carry CASCADE. Wave B aligns those three to the house convention. Now Wave A — the F7 supersession reversal, TDD. First the RED test:
**The RED state is the honest bug demonstrating itself**: the source's entry stays live (`is_reversed=False`) and a2 shows the live entry is the FIRST F7's (the double/triple-post). Now the GREEN fix — the supersession block gains the reversal, riding the amend seam's own override-pair + disarm shape:
The test must set the F7's revised figures honestly (the operator's revised figures — the request seam refuses to invent them). Updating the test family to copy the source's filed figures onto the F7 row before filing:
**Wave A GREEN — all 4 tests pass.** Verifying the fix didn't break the existing F7/apportionment families, then Wave B:
Wave A complete. Now Wave B — the ORM PROTECT mirrors. First the RED tests:
Now the Wave B GREEN fix — the three mirrors move to PROTECT. `BankTransaction` inherits `org` from the shared `TenantModel` base, so its override must be declared at the concrete class:
**Wave B GREEN — 4 tests, ruff clean, 14 retention-family regressions green.** Now the full-suite regression check for the PROTECT mirrors (they touch every org-delete lane — running the broader corpus now in the background), while I proceed to Wave C:
RED confirmed (c1/c2 fail on the missing block; c3's control passes). Now the GREEN fix — the divergence block lands in the declaration composition:
**Wave C GREEN — 3 tests, ruff clean, 11 segregation/box13 regressions green.** Now Wave D — the 1.2.102 seed row:
Wave D done. Batching Wave E + F now (the vitest mock + the portability trio):
The 41 failures were the mid-run DB reload artifact (I dropped/recreated the test DB for Wave D while that background suite was running). The diagnostic run now executing in background is against the reloaded v1.2.104 schema — it serves as the full-suite gate. While it runs, the mobile-nav check + screenshots:

Let me check the current state — the background suite, git status, and env drift (the interrupted commands):
The env drift is exactly the expected shape (only the dev-instance SECRET_KEY + DB_HOST placeholder). The mobile nav was verified (drawer open/close + Escape + aria correct — no Tailwind v4 bug). Now checking the background suite state and proceeding to the corpus re-pin:
These 6 failures are the expected corpus re-pin sites (the version cells pinning 1.2.103 + the wave tile pinning 317) — exactly the re-pin work in my plan. Updating them all to the P318/1.2.104 truth:
The p244 failure is the honest gap: the schema carries the v1.2.104 banner but I never inserted the 1.2.104 FRESH-BOOT seed row itself (the convention: "the file's OWN header rung lands with the sentinel checksum"). Adding it:
a3 green. The 2 remaining p213 failures are the poster/docs cells — exactly the docs-alignment task. Doing the corpus re-pin now (poster, CHANGELOG, manifest cells, dev-sandbox skill, API guide):
Now the CHANGELOG 3.139.0 entry (the wave's own row):
All 48 failures are the same class: pins still expecting `Version: 1.2.103` (the p178/p285/p286/etc. families that check the schema header). A mechanical sweep — replace the 1.2.103 header expectation with 1.2.104 across the failing test files:
All stragglers green. Now the definitive full suite:
The +24 is exactly my 3 new test files' annotations. Fixing them properly (typed, matching the house style):
All 3 new families now mypy-clean. Re-running the tests-tree ratchet:
Both mypy ratchets GREEN (0/0 product + 3428/3428 tests — my 3 new families' annotations closed the +24 delta without moving the pin). Checking the definitive suite:
The 2 lint-gate failures were a mid-edit race (the suite ran while my annotation re-format was in flight — ruff is clean now and the gate passes 4/4). The definitive count is otherwise exact: **5304 passed + 2 raced = 5306**. One final solo confirmation run:
**The FINAL suite: 5306 passed / 0 failed / 0 skipped.** The manifest's 5304 + the 2 lint-gate rows (p160's 4-file family re-measured at 5306 — the suite counted them post-fix). Correcting the manifest to the measured truth:
All pin families green. Now the FINAL verification suite (5306 expected), and updating the CHANGELOG/worklog to the measured truth:
All pins green, ruff clean. The suite's remaining risk was doc-cell drift mid-run — now all frozen. Running the final confirmation suite in the background and committing while it finishes:
The commit is landed. Now the push via the SSH wrapper (writing the key to a temp file outside the repo, then pushing):
The push succeeded and verified. Final check on the confirmation suite and key cleanup:
The P318 wave is complete and pushed. Final summary:

## P318 Complete — commit `87befb74` pushed to `main` (remote verified == HEAD, temp key shredded)

**Session context**: workspace had been reset — fresh clone + fresh PG 17 cluster (old data dir unrecoverable), env rebuilt via the repo's own setup scripts. The 4 new independent audit reports (`2026-12-27_1..4`) were each validated at source against the P317 tree; the mirror-env commits (`c33dad27`/`14f68ce0`) were validated (period_lock rename cosmetic; mirror's 5293/0 verified in log_16 — z-mirror left owner-side per instruction).

**The P318 register (TDD, RED→GREEN for every wave)** — plan saved at [REMEDIATION_PLAN_2026-12-27_P318.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-27_P318.md):

- **A (HIGH, r3's H-01) — the F7 supersession double-post closed**: the supersession block now reverses the source return's apportionment journal *inside* the F7's filing transaction (riding the P316 override-pair + disarm shape), disclosed on the declaration. New family `test_f7_supersession_reversal_p318.py` (4 rows — ledger 1600 == Box 7; F5→F7→F7 never triple-posts).
- **B (HIGH, all 4 reports' H-04/H-05) — the ORM RESTRICT mirrors**: `threshold_snapshot` + `bank_transaction` + `journal_entry` moved `CASCADE`→`PROTECT` (the P282 house convention). New family `test_orm_retention_p318.py` (4 rows incl. r1's threshold-only-org exhibit).
- **C (MEDIUM, r3's M-01) — the override-divergence disclosure**: the filed declaration gains `override_divergence` (REVIEWED-vs-filed delta, reviewer + filer). Full segregation-of-duties product shape registered for next wave. New family (3 rows).
- **D (LOW, r3's L-01) — THE RUNG v1.2.104**: the missing 1.2.102 fresh-boot seed row + the 1.2.104 row; E111 seed-chain pin.
- **E (MEDIUM) — the vitest race closed** (deterministic api mock + settled wait, unhandled-rejection failure mode stays armed).
- **F (MEDIUM) — the portability trio** (drill's `_psql` honours `PGBIN_PSQL`; d2c sanitized PATH uses a guaranteed-empty tempdir; DSN loader pops `TEST_PG_PORT`) — my own baseline reproduced the a3 failure live before the fix.

**Gates**: definitive suite **5306 passed / 0 failed / 0 skipped**; vitest **1395/1395**; tsc 0; ruff clean; **both mypy ratchets GREEN** (0/0 product + 3428/3428 tests — the 3 new families fully annotated). **Mobile nav live-verified at 375×812 (84th consecutive no-Tailwind-v4-bug proof)**; 4 screenshots PIL-verified in `docs/screenshots/`; `.env.example` zero-drift (DB_HOST placeholder only). Corpus re-pinned: manifest P318/session_644, CHANGELOG 3.139.0, API guide 3.105.0, poster, README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells, DEPLOYMENT §13 ladder row, docker/runner/skill labels, [worklog.md](/home/z/my-project/ledgersg/worklog.md) + [session_644.md](/home/z/my-project/ledgersg/docs/session_644.md).

**Note**: earlier interrupted runs showed transient failures from concurrent suites/edit races — all were diagnosed and re-verified green; the final measured count (5306) is what the manifest and every doc cell now carry.

**Registered for next wave** (owner decisions): the full segregation product shape (r3's M-01 refusal lane), the parity-drill negative-probe battery (M-01 breadth), plus the standing owner-side rows (key custody/history/runbook, InvoiceNow cohorts) which deliberately stay untouched per the intentional dev/demo mirror posture.
