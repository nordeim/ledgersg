# P283 (session 572) completion report — the retention-aware archival tier

**Status: COMPLETE.** The plan executed A→B→C; the standing gates green at the measured counts.

## The register after P283

1. The z-mirror image rebuild — the OWNER's (no feedback received).
2. The Django 6.1 upgrade — skipped per the owner's instruction.
3. The statutory turnover monitor (calendar-year + prospective bases) — still REGISTERED (a tax-owner ruling).
4. The cohort/transaction-date ruling — still REGISTERED (a tax-owner ruling).
5. The IRAS-exception policy beyond F7 — still REGISTERED.
6. The bounded-batch reconciliation row — **measurement-backed REGISTERED at 10k** (the coverage rebuild at 10,000 documents: 3.67s, 2,725 docs/s — the 60s ceiling HOLDS; the read-side batching graduates only on a ceiling failure, per the P278 rule; scripts/measure_rebuild_p283.py is the reproducible probe).
7. The normalized child-table composition — still REGISTERED (the alternative shape).
8. The GitHub metadata rows (the branch-protection ask) — still REGISTERED (an owner's repo-settings action).
9. The retention-aware ARCHIVAL tier (LSG26-M05's last arm) — **LANDED this wave** (the export-before-purge guarantee, structural: no archive, no purge).

## The measured gates

pytest **4802** (4792 + 10; 0 failed 0 skipped) · vitest holds **1381** (168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema holds **v1.2.96** · census holds **48/157** · e2e:full **86/86** (the 48th consecutive mobile-nav proof) · badge **6269**.

## The honest boundaries

- The archive is a FILE in the operator-named directory (the warm-storage tier) — the DB is where the evidence LIVED; after the purge it must not (a table row would be a shadow purge).
- The digest covers the EVIDENCE (the document minus the volatile envelope keys); the full file still carries the envelope (self-describing) — the receiver strips the same two keys to re-derive.
- The measurement (3.67s at 10k) is THIS sandbox's number (the test DB, warm caches); the 60s ceiling guards the pathological class, not the noise floor.
