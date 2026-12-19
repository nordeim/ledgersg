# LedgerSG P259 — Session 524 Completion Report (2026-12-19)

**Status: COMPLETE — the full certification green.** backend pytest **4481/4481** · vitest **1343/1343 (165 files)** · e2e **86/86** · tsc/eslint **0** · the tests mypy ratchet **3432** · the product ratchet **0/0** · ruff clean (the bare gate) · badge **5910** · schema HOLDS v1.2.87 · census HOLDS 48/157. Committed & pushed to `main`.

## The wave (the P258 plan's REGISTERED follow-on, per [docs/REMEDIATION_PLAN_2026-12-19_P259.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P259.md))

The upstream pull was the owner's push of the session-522 log (docs-only, no new audits) — the wave is the previous plan's REGISTERED row: the apply-family marker hardening, report 7's C1 deeper ask, re-validated at source:

**The p243 insertion bug (position-proven at the current tree):** the extraction span `-- P243` (offset 489621) → `-- P236` (510093) — 20,472 chars — contains FOUR foreign blocks inserted after the script was written: the **P244 ledger rung** (497828, full DDL), the **P245 linkage rung** (500872, full DDL), the **§P258 composite-FK block** (501794, full DDL), and the trailing evidence region. A re-run shipped all four to database A, then failed the era-pinned 45/150 census AFTER the commit — the audit's exact interrupted-run shape. The sibling survey: p244/p249/p251 verified CLEAN (p240/p241 spans carry only prose mentions — harmless).

**The fix (3 seams, 4 test rows, RED-first):**
1. **The end-fence**: the extraction's END is the block's own trailing separator (the first `-- ─────────────` after the start marker) — never the distant P236 header that four rungs drifted in front of.
2. **The guard**: the shared `scripts/_extraction_guard.py` (`guard_foreign_rungs`) refuses any span carrying a foreign `-- PNNN` header BEFORE any database is touched.
3. **The census pin**: the era-pinned 45/150 re-aimed to the live 48/157 pair (the second half of the interrupted-run shape — the era pin refused every LEGITIMATE re-run on the live tree).

**The live proof:** the guarded p243 re-run is green on both databases. The guard demonstrably works — it caught a line-initial `-- P259` header my own Wave B doc edit introduced mid-flight (reworded; comment prose never opens with the rung-header shape — now a recorded rebuild-lesson).

**Wave B (doc-truth):** the P243 block's stale adjacency comment corrected (three rungs intervene between it and the §P236 header); the rung ledger re-stamped `p259_extraction_fence`.

## The standing register after

- **REGISTERED**: the apply-family scripts' adoption of `_extraction_guard` as they are next touched (p244/p249/p251 verified clean at this tree — no immediate change needed); the NEXT z-mirror refresh (standing — Docker unavailable in the authoring sandbox).
- **IGNORED**: the dev/demo-posture family per the owner's standing instruction (the z_sandbox dev environment unchanged).
