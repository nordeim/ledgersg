# REMEDIATION_PLAN_2026-12-19_P259

**The wave's register:** the P258 plan's REGISTERED follow-on — the
apply-family scripts' individual marker hardening (the p243
insertion fix — report 7's C1 deeper ask), re-validated at source
this session against the CURRENT tree (`448d5136`, the owner's push
of the session-522 log; docs-only — no new audits, no code changes).

**The dev/demo-posture family stays IGNORED** (the owner's standing
instruction — no z_sandbox env changes).

---

## The validated rows (this session's own source checks)

### A — the p243 extraction span's four foreign blocks (report 7's C1 insertion class)

**VALIDATED AT SOURCE (position-proven):** `apply_p243_rung.py:92-95`
extracts `-- P243. The five-report validation rung` (offset 489621)
→ `-- P236. The journal-invariant backstop rung` (offset 510093) —
a 20,472-char span that now contains **four** foreign blocks inserted
after the script was written:

1. `-- P244. The schema-rung ledger rung` (offset 497828 — schema
   line 9914; a full DDL block: the `core.schema_rung_history`
   table + its RLS + its policy + the fresh-boot seed);
2. `-- P245. The settlement cash/GL linkage rung` (offset 500872 —
   line 9972; the linkage columns + the at-most-one CHECK + the
   append-only trigger);
3. **the §P258 composite-FK block** (offset 501794 — line ~9990; my
   own wave's `-- P258 (report 5's LSG21-H04` header + the three
   parents' UNIQUE + the composite FK swaps);
4. P243's own trailing evidence-comment region (prose only —
   harmless).

A p243 re-run therefore executes ALL FOUR blocks on database A,
then fails the era-pinned `45/150` census assertion AFTER the DDL
has committed (psql runs each `-c` in its own transaction), exits
before database B, and — pre-P258 — could still be stamped by the
un-gated stamp writer. The P258 ordered-history gate now refuses a
regressive stamp, but the mid-span DDL contamination itself remains:
the audit's exact words — "a release can report the expected version
while ordinary account, settlement or journal operations encounter an
incompatible schema."

**The sibling survey (the whole apply-family, extractor-executed):**
`apply_p244` (2,960c) CLEAN · `apply_p245` (9,137c) contains only the
P258 comment header as prose (the composite DDL lands AFTER P245's
seed close — outside the span) · `apply_p249` (6,620c + the P258
append_event pair) CLEAN · `apply_p251` (4,480c) CLEAN · p228-p242
extractors checked (p240/p241 spans contain only prose mentions;
p242/p244/p249/p251/p253 fully clean). **The one real insertion bug
is p243's.**

### The fix (the audit's own acceptance, adapted to the house doctrine)

1. **The end-fence marker** — the P243 block's own trailing separator
   (`-- ─────────────` before the P244 header) becomes the
   extraction's END: `sql.index("-- ─────────────", start)` — the
   first separator after the block's start, not the distant P236
   header that later rungs drifted in front of. The span shrinks to
   the P243 block alone (~8KB), the four foreign blocks drop out.
2. **The foreign-block refusal postcondition** — the script gains a
   scan row: the extracted SQL must contain NO `-- P\d{3}` header
   other than its own (`P243`); a foreign header REFUSES the apply
   with the explicit message before ANY database is touched (the
   audit's "block promotion until every target passes" — here
   applied to the extraction itself).
3. **The same refusal lands on the whole apply-family base** — the
   shared check rides `_stamp_schema_rung.py` as a new
   `--guard-extraction` helper? No — the scripts are standalone; the
   honest shape is a shared `_extraction_guard.py` module the family
   imports: `guard_foreign_rungs(sql, own_pnnn)` — used by p243 now;
   the family's other scripts adopt it as they are next touched
   (REGISTERED for the future waves; p244/p249/p251 verified clean
   this session, so no immediate change).

**Oracle rows (RED-first):**
- r1  the p243 span contains no foreign rung headers (the
      extraction's own postcondition — RED now: four foreign blocks).
- r2  the extraction's END fence is the block's own trailing
      separator (the span size shrinks from ~20.5KB to the P243
      block alone; the P236 header is no longer the end marker).
- r3  the guard refuses a synthetic span with a foreign header (the
      unit row for `_extraction_guard.guard_foreign_rungs`).

### B — the P236 header itself (the drift-sentinel row, doc-truth only)

The `-- P236. The journal-invariant backstop rung` header at 510093
no longer immediately follows the P243 region (four blocks
intervene) — the schema's own comment at 9780-9783 ("immediately
before the §P236 header") is stale. The comment is corrected to name
the actual adjacency (the P258 composite-FK block, then the P236
region) — the doc-truth row, no behavior.

---

## The waves

- **Wave A** (the p243 insertion fix): the end-fence + the
  `_extraction_guard` module + the script's own postcondition scan
  (3 RED rows first — the audit's C1 acceptance adapted to the
  house's rung-script doctrine).
- **Wave B** (doc-truth): the P243 block's own adjacency comment +
  the plan's register rows in the corpus (the standing REGISTERED
  entry closes — the p243 insertion fix is DONE, the NEXT mirror
  refresh remains standing).

**Out of scope (REGISTERED for P260+):** the remaining apply-family
scripts' adoption of `_extraction_guard` (p244/p249/p251 verified
clean this session — they adopt the guard as they are next touched);
the NEXT z-mirror refresh (standing — Docker unavailable in the
authoring sandbox).

## The certification bar

backend pytest (the +3 new rows ride the suite) · vitest 1343 ·
tsc/eslint 0 · e2e:full 86 · both mypy ratchets at their pins ·
ruff clean (the bare gate) · the corpus re-pin to P259 (manifest,
CHANGELOG 3.99.92, the count sweep, the poster, the API guide's
P259 Addendum, the sandbox skill, the docker family, session_524 +
completion report + worklog).
