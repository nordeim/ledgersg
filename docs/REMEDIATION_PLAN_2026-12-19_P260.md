# REMEDIATION_PLAN_2026-12-19_P260

**The wave's register:** the P259 plan's REGISTERED follow-on — the
apply-family scripts' adoption of `_extraction_guard` — executed
family-wide this session (the upstream pull `ae8e9ccf` was again
docs-only: the owner's push of the session-524 log; no new audits,
no code changes).

**The dev/demo-posture family stays IGNORED** (the owner's standing
instruction — no z_sandbox env changes).

---

## The validated register (this session's own source survey)

Every one of the 18 apply-family scripts was classified by its SQL
source shape:

1. **The marker-pair extractors — the insertion-class surface (8):**
   `p240` `p241` `p242` `p243` `p244` `p245` `p249` `p251`. Each
   extracts a span between two `sql.index("...")` markers from
   `database_schema.sql` — exactly the shape the P244/P245/P258
   insertion corrupted for p243 (report 7's C1). p243 is guarded
   (P259); the remaining **seven are un-guarded** — all verified
   CLEAN at this tree (no foreign rung headers inside their spans
   today), but a future rung inserted inside any span would ship
   silently on a re-run.
2. **The signature-slice family (immune by construction):** p227
   `_bodies`, p228 `extract_twin` — slices from a
   `CREATE OR REPLACE FUNCTION ... (` signature to the function's
   OWN closing `$$;`. A foreign rung cannot ride inside a span that
   ends at the function's own terminator.
3. **The inline-SQL family (immune):** p229, p231, p232, p233,
   p235, p236, p239, p253 — the SQL is embedded in the script
   itself (or the rung's statements are inline heredocs); there is
   no schema-file extraction to contaminate.

**Docker remains unavailable in the authoring sandbox** — the NEXT
z-mirror refresh stays REGISTERED as standing posture (unchanged
from P258/P259).

## The wave

**Wave A — the family-wide guard adoption (the C1 defense
completed):** each of the seven un-guarded marker-pair extractors
(p240, p241, p242, p244, p245, p249, p251) gains the
`_extraction_guard.guard_foreign_rungs` consultation at its
apply/psql boundary — BEFORE any database is touched (the P259
shape, now the family doctrine). The p249 case guards BOTH blocks
(the `_rung_sql()` span AND the `_append_event_block()` companion —
the P258 append_event pair rides its own extraction).

**The adoption shape (uniform):**

- the `_extract`/`_rung_sql`-taking-scripts (p240/p241/p242): the
  guard call rides inside `apply()` alongside the extraction, the
  same seam p243 uses;
- the `_rung_sql()`-own-reading scripts (p244/p245/p251): the
  guard call rides at the `sql = _rung_sql()` site in `main()`;
- p249: both blocks guarded before the first psql invocation.

**Oracle rows (RED-first):**
- r1  every marker-pair extractor script (the 8, including p243)
      calls `guard_foreign_rungs` before any database is touched
      (the source-scan row: each script's text contains the guard
      consultation at its apply boundary).
- r2  the guard admits each of the 7 scripts' LIVE extractions
      (executed against the current schema — None for every one:
      the family is clean today, and the adoption changes no
      behavior for clean spans).
- r3  the refusal path is live: a synthetic foreign-header span
      refuses with exit 1 before any psql call (the unit row —
      the P259 r3 shape, now pinned for the family).

**Out of scope (REGISTERED forward):** the NEXT z-mirror refresh
(standing — Docker unavailable); the signature-slice + inline
families need no guard (immune by construction — documented in
this plan as the class map).

## The certification bar

backend pytest (the +3 new rows ride the suite) · vitest 1343 ·
tsc/eslint 0 · e2e:full 86 · both mypy ratchets at their pins ·
ruff clean (the bare gate AND the lint-scripts gate — the P259
lesson) · the corpus re-pin to P260 (manifest, CHANGELOG 3.99.93,
the count sweep, the poster, the API guide's P260 Addendum, the
sandbox skill, the docker family, session_526 + completion report +
worklog).
