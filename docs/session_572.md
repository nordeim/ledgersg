# Session 572 — P283: the retention-aware archival tier (2026-12-21)

## The inputs and the scoping pass

The owner's brief centred on session_570/571 (the P282 wave at 59b9d2cb + the owner's session_571 re-upload). The environment survived intact (PG v1.2.96, Redis, venv). The register's strongest non-ruling row: the retention-aware ARCHIVAL tier — LSG26-M05's original recommended fix ("introduce retention-aware archival/legal hold, RESTRICT, and a separately authorised purge") had every arm landed except the archival: the P282 purge deleted the evidence with no export. The plan: docs/REMEDIATION_PLAN_2026-12-21_P283.md — the export-before-purge guarantee, made STRUCTURAL.

## The waves (TDD; 10 backend rows + the 10k measurement)

- **Wave A — the archival serialization:** retention_service.archive_return + archive_document_and_digest (the PDPA export convention: the canonical JSON — sorted keys, deterministic separators — + the SHA-256 digest over the EVIDENCE basis: the document minus the volatile envelope keys archived_at/archived_by, so the same evidence always digests the same). The children are read from the LIVE rows before any delete (never a post-hoc reconstruction) in a self-describing envelope (archive_version, schema_version, org, the period, the operator).
- **Wave B — the export-before-purge guarantee (structural):** --archive-dir is REQUIRED for --purge --commit (no archive, no purge); the dir must exist (the purge never creates trees); the target return_<id>.json must not exist (a prior archive is never overwritten — the append-only doctrine at the file level); the archive lands BEFORE the deletes; the CRITICAL audit row carries the archive path + the SHA-256 (the receiver re-derives by stripping the same two envelope keys — the round-trip row proves it).
- **Wave C — the bounded-batch 10k measurement:** the coverage rebuild at 10,000 documents — 3.67s (2,725 docs/s) on this sandbox's test DB; the register's 60s ceiling HOLDS — the row stays measurement-backed REGISTERED at 10k (the P278 rule: the batching graduates only on a ceiling failure). scripts/measure_rebuild_p283.py is the reproducible probe.

## The finds along the way

- The digest's basis: the first form digested the full document — the volatile archived_at broke the determinism (the same evidence, two calls, two digests). The honest basis: the evidence minus the envelope's clock (the PDPA convention digests the SUBJECTS, never the response envelope).
- The probe's bulk_create hit the doc_type enum cast (the UNNEST batched INSERT doesn't cast) — the raw-SQL set-based creation (generate_series) is both faster and clean at this scale.
- The first measurement run's cleanup failed (the SET LOCAL rode outside the delete's transaction — a no-op) and left its org behind (the PROTECT mirror proving itself again); the residue purged through the wave's own purge path, and the script's finally block now owns the transaction.
- The P282 purge lane's committed rows re-aimed to the new requirement (the blind sed over-reached into the hold rows — each reverted by hand).

## The gates

pytest **4802** (4792 + 10; 0 failed 0 skipped) · vitest holds **1381** (168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema holds **v1.2.96** (no rung — the archival is service + command surface only) · census holds **48/157** · **e2e:full 86/86 (7.0m — the 48th consecutive mobile-nav no-Tailwind-v4-bug proof)** · badge **6269**.

## The corpus re-pin

The manifest (backend 4802 · badge 6269 · the P283 note · session_572) · CHANGELOG 3.105.0 · AGENTS 3.105.0 + the count rows + Total Passing 6,269 · CLAUDE 2.190.0 · README badge + standing gate + the expected-output comment · TESTING.md · BACKEND_STATUS · the PAD · the poster (12 surfaces) · both sandbox SKILLs + the hostinger SKILL + the docker runner's expect-lines (4802/1381/86 at v1.2.96) + the z-summary's P283 upstream row + session pointer · the API guide's P283 Addendum (the archive-before-purge form) · 5 screenshots.
