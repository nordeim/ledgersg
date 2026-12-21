Starting the P283 wave. Refreshing the workspace and centering on the handoff:
The owner pushed `docs/session_571.md` (113 lines — more than a re-upload). Merging and reading it completely:
session_571 is my P282 narrative re-uploaded — the handoff is centered. Environment check + baseline, then scoping P283 from the register:
Environment intact (v1.2.96), baseline running. Scoping P283 — grounding the archival tier's design (the export idiom first):
The PDPA idiom is the exact template (the canonical JSON + the SHA-256 digest riding the audit row). Checking the bounded-batch row's measured origin:
The row's own rule: batching graduates only if a measurement fails the ceiling. Finding the benchmark surface:
Writing the P283 plan:
Plan written. Reading the current service form to ground the archive seam:
Writing the Wave A RED lane (the archival serialization):
**RED confirmed (4 failed).** Writing the archival serialization into the service:
Now the archive functions themselves (after `_audit`):
The DB's NUMERIC(19,4) scale wins — fixing the lane's expectation:
The volatile `archived_at` breaks the digest determinism — the digest must cover the *evidence*, not the envelope's clock (the PDPA convention digests the subjects, not the response). Fixing the basis:
The lane's own derivation must mirror the basis (strip the envelope keys):
**Wave A GREEN — 4/4.** Wave B: the purge's archive integration. First the service:
Now `_audit` gains the archive fields:
Now the command's `--archive-dir`:
Now the command's purge block (the requirement + the pass-through):
The P282 purge rows need the archive-dir now (the requirement bites before the service). Updating them + writing the Wave B rows:
Now the Wave B rows (appending to the P283 lane):
The `op=` form calls still miss the dir. Reading the actual shapes:
The blind replace hit the hold rows too. Fixing c6/c7/c8 individually:
All 36 green — Wave B complete. Now Wave C: the 10k measurement. Reading the rebuild's entry point:
Writing the 10k measurement script:
The `SET LOCAL` must share the delete's transaction. Fixing the cleanup:
The first run's residue (its org survived the failed cleanup). Purging it, then re-running:
The bulk_create hits the enum-cast bug; switching the probe's creation to raw SQL:
**The 10k measurement: 3.67s (2,725 docs/s) — the ceiling HOLDS.** The row stays measurement-backed REGISTERED at 10k. Checking the baseline + updating the command's docstring:
The static gates while the baseline finishes:
The service's document type + the lane's new_data narrowing:
Mypy holds 3428. Checking the baseline:
The baseline looks stuck at 65% (~40 min). Checking the process + DB locks:
A client-side hang in the MFA token family (idle in transaction). The baseline's count is already known (4792) — killing it and running the full final directly:
4802 total ✓ (the 3 failures are the expected re-pin class naming P282). Starting vitest + the corpus re-pin:
The corpus rows pass. Checking vitest:
**vitest holds 1381/1381.** Now the e2e (48th mobile-nav proof) — restarting the dev servers on the current code first:
**e2e: 86/86 — the 48th consecutive mobile-nav proof!** Capturing the screenshots:
All 5 screenshots valid. Writing the session docs + worklog:
Committing and pushing:
## P283 Complete — pushed to `main` on GitHub (`9ed6e80c..617f83d0`)

Continuing from session 571's handoff: the register's strongest non-ruling row was **LSG26-M05's last arm** — the original recommended fix ("retention-aware archival / legal hold / RESTRICT / authorised purge") had every piece landed except the archival: P282's purge deleted evidence with no export. **P283, "the retention-aware archival tier"** (the plan: [docs/REMEDIATION_PLAN_2026-12-21_P283.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-21_P283.md)) made the export-before-purge guarantee **structural**.

### The waves
- **Wave A — the archival serialization:** `archive_return` + `archive_document_and_digest` in [retention_service.py](/home/z/my-project/ledgersg/apps/backend/apps/core/services/retention_service.py) — the PDPA export convention (the canonical JSON + SHA-256), with the digest covering the **evidence basis** (the document minus the volatile `archived_at`/`archived_by` envelope keys, so the same evidence always digests the same). The children are read from the LIVE rows before any delete — never a post-hoc reconstruction
- **Wave B — the structural guarantee:** `--archive-dir` is REQUIRED for `--purge --commit` (no archive, no purge); the dir must exist (never creates trees); a prior `return_<id>.json` is never overwritten; the archive lands BEFORE the deletes; the CRITICAL audit row carries the archive path + the digest (the round-trip lane proves the receiver can re-derive)
- **Wave C — the bounded-batch 10k measurement:** the coverage rebuild at **10,000 documents — 3.67s (2,725 docs/s)**; the register's 60s ceiling HOLDS — the row stays measurement-backed REGISTERED at 10k (the P278 rule: batching graduates only on a ceiling failure). [scripts/measure_rebuild_p283.py](/home/z/my-project/ledgersg/scripts/measure_rebuild_p283.py) is the reproducible probe

### The finds along the way
1. The digest's first form broke determinism (the volatile timestamp) — fixed to the evidence basis (the PDPA convention digests the subjects, never the envelope)
2. The probe's `bulk_create` hit the `doc_type` enum cast (the UNNEST path) — switched to set-based raw SQL
3. The first probe's cleanup failed (`SET LOCAL` outside the delete's transaction — a no-op) and its org survived (the PROTECT mirror proving itself); the residue purged through the wave's own purge path, and the script's `finally` now owns the transaction

### Measured gates (all green)
pytest **4802/4802** (4792 + 10; 0 failed, 0 skipped) · vitest **1381/1381** (168 files) · tsc 0 · eslint 0 · ruff 0 · mypy holds **3428** · schema holds **v1.2.96** (no rung — service + command surface only) · census holds **48/157** · **e2e:full 86/86 (7.0m) — the 48th consecutive mobile-nav no-Tailwind-v4-bug proof** · badge **6269**

### Docs & artifacts
[session_572.md](/home/z/my-project/ledgersg/docs/session_572.md) + [completion report](/home/z/my-project/ledgersg/docs/P283_session572_completion_report.md), CHANGELOG 3.105.0, the full corpus re-pin (AGENTS/CLAUDE/README/PAD/poster/TESTING/BACKEND_STATUS/DEPLOYMENT/hostinger SKILL/docker family — runner expect-lines now 4802/1381/86), the **API guide P283 Addendum** (the archive-before-purge form), worklog, .env parity confirmed, and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p283-login.png), dashboard, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED**: the turnover monitor + cohort ruling (tax-owner rulings), the IRAS-exception policy beyond F7, the normalized child-table alternative, the GitHub branch-protection rows (the owner's repo-settings action), your z-mirror rebuild, and Django 6.1 (skipped per your instruction).
