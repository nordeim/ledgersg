Session 524 — the P259 wave (the p243 insertion fix).

The upstream pull (`448d5136`) was the owner's push of my own
session-522 log — docs only, no new audits, no code changes. The
wave is therefore the **P258 plan's REGISTERED follow-on**: the
apply-family scripts' marker hardening (the p243 insertion fix —
report 7's C1 deeper ask), re-validated at source first.

**The re-validation (position-proven at the current tree):** the
p243 extraction span (`-- P243` at offset 489621 → `-- P236` at
510093; 20,472 chars) contains FOUR foreign blocks inserted after
the script was written: the P244 ledger rung (497828 — full DDL),
the P245 linkage rung (500872 — full DDL), the §P258 composite-FK
block (501794 — full DDL), and the trailing evidence region. A
re-run ships all four to database A, then fails the era-pinned
45/150 census AFTER the commit — the audit's exact interrupted-run
shape. The sibling survey (every apply-family extractor executed
against the live schema): p244 (2,960c) / p249 (6,620c + the P258
append_event pair) / p251 (4,480c) all CLEAN; p240/p241 spans carry
only prose mentions (harmless).

**The fix (Wave A, 4 test rows, RED-first):**
1. the extraction's END fence is the block's OWN trailing separator
   (the first `-- ─────────────` after the start marker) — the four
   foreign blocks drop out of the span;
2. the shared `scripts/_extraction_guard.py` (`guard_foreign_rungs`)
   refuses any span carrying a foreign `-- PNNN` header BEFORE any
   database is touched;
3. the era-pinned 45/150 census re-aimed to the live 48/157 pair
   (the second half of the interrupted-run shape — the era pin
   refused every LEGITIMATE re-run on the live tree).

**The live proof:** the guarded p243 re-run is green on both
databases (the guard admits the clean span, all four rider
backstops green at the live census pair) — and the guard
self-proven mid-flight: it caught a line-initial `-- P259` header
my own Wave B doc edit introduced (reworded; comment prose never
opens with the rung-header shape — now a recorded rebuild-lesson).

**Wave B:** the P243 block's stale adjacency comment corrected
("immediately before the §P236 header" — three rungs now
intervene); the rung ledger re-stamped `p259_extraction_fence`.

**The environment:** redis + web restarted (the recycle pattern);
backend + PG survived. The full certification: backend 4481/4481 ·
vitest 1343/1343 · tsc/eslint 0 · both mypy ratchets at their pins ·
ruff clean · e2e 86/86 · the corpus gates · the mobile-nav
discipline live-verified at 375px again · 5 screenshots PIL-verified
· the .env.example sweep zero-drift.

The corpus re-pin to P259 landed across every surface; the
completion report carries the final counts.
