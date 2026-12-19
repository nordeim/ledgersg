Session 522 — the P258 wave (the REGISTERED families' remediation).

The upstream pull (`49d152dd`) brought the owner's push of the
session-521 log plus the VPS runbook family (`hostinger_vps_
deployment_runbook.md` + summaries 6/7) from a separate exploration
— no new audit reports, no code changes. The wave is therefore the
P257 plan's REGISTERED follow-ons, re-validated at source first, PLUS
the runbook's §11 doc-truth rows (all 8 live-verified; 5 fixed).

**The re-validation register (each row checked at the tree):**

1. H1 — the §P249 rung block carried ZERO append_event text: an
   upgraded DB keeps the pre-P249 function whose whitelist lacks the
   coverage row (42501 on explicit coverage emissions). CONFIRMED.
2. C1 — the stamp writer stamped the current file's version/hash
   with no ordered-history gate; the apply scripts carried no
   post-apply parity probe. CONFIRMED.
3. LSG21-H04 — the three evidence columns were single-column FKs:
   the cross-tenant evidence link had no DB-level refusal. CONFIRMED.

**The three waves (6 rows, all RED-first GREEN):**

- **Wave A** — the P249 rung's `append_event` replacement (the
  `_append_event_block` extractor + the ordered block pair + the
  normalized-definition parity postcondition before the stamp); the
  `_stamp_schema_rung` ordered-history gate (numeric tuple
  comparison; live-proven: 1.2.86 refused / 1.2.87 idempotent /
  1.2.88 allowed); `tests/security/test_migration_runner_
  assurance_p258.py` 3 rows.
- **Wave B** — the composite-FK rung: the evidence columns become
  org-scoped (`FOREIGN KEY (org_id, linked_*) REFERENCES
  parent(org_id, id)`; the parents' `UNIQUE (org_id, id)` via the
  DO-block idempotent shape — `ADD CONSTRAINT IF NOT EXISTS` is not
  valid PostgreSQL); applied to both live DBs; the census HOLDS
  48/157; the ledger re-stamped `p258_composite_fk_backstop`;
  `tests/gst/test_settlement_composite_fk_p258.py` 3 rows (the
  cross-tenant refusal pinned to the composite FK's own name).
- **Wave C** — the VPS doc-truth wave (the runbook §11's rows 1/2/
  3/5/6): the census end-state 48/157 (+ the four era-marked
  sites), 165 files, the framework-migrate wording, the status
  header's era marker, the A.15 wipe appendix pointer.

**The environment:** redis + web restarted (the recycle pattern);
backend + PG survived. The full certification: backend 4477/4477 ·
vitest 1343/1343 · tsc/eslint 0 · both mypy ratchets at their pins ·
ruff clean · e2e 86/86 · the corpus gates · the mobile-nav
discipline live-verified at 375px again · 5 screenshots.

The corpus re-pin to P258 landed across every surface; the completion
report carries the final counts.
