# Session 506b — the remediator's walk: P249, the GST InvoiceNow coverage ledger (audit 1's LSG16-H03 High)

The owner's `docs/session_506.md` carries the session-505 transcript;
this file records the session-506 remediator's walk (the P249 wave).

## The walk

1. **The P248 validation**: the tree stood at the certified P248
   state (`020eb83f`); the pull brought the owner's session log. The
   services were live; the break-glass module spot-checked green (5/5).
2. **The P249 scope decision** (ADR-P249-0): the register's heaviest
   row — the H03 coverage ledger's backend core (the plan:
   `docs/REMEDIATION_PLAN_2026-12-18_P249.md`). The grounding found
   the InvoiceDocument model DOES carry the PURCHASE_* types (the
   build materialises BOTH directions), the transmission log carries
   the `iras_submission_id` evidence, and no purchase/coverage model
   existed — the honest gap.
3. **TDD RED**: the 7-row service module (the build, the
   earlier-of boundary, the idempotence, the declaration + the
   duplicate refusal, the never-submitted gap + the overdue set, the
   activation honesty).
4. **GREEN lessons**: the peppol conftest's fixtures were dead code
   (`tests/conftest.py` is not an ancestor of `apps/peppol/tests/` —
   the module moved to `tests/peppol/`); the GSTReturn's box fields
   (`box7_input_tax_claimable`/`box8_net_gst`/`box9_imports_under_schemes`);
   the transmission log's real status vocabulary (DELIVERED, never
   "TRANSMITTED"); freezegun absent → the monkeypatch freeze.
5. **The rung** (v1.2.85): the `gst.invoicenow_coverage_document`
   table + the unique identity + the computed-at-read status + the
   seed; the census 46 → 47/151; both databases applied + stamped
   (`scripts/apply_p249_rung.py`).
6. **The API**: the member-open GET (the honest activation note)
   + the filer-gated POST (the typed refusals). The 4-row view
   module green (the stranger 403, the duplicate 400, the
   declaration + the read).
7. **The gates**: the schema-doc drift gates (the runbook §3 count
   47, the schema VERSION CHANGELOG row, the DEPLOYMENT §13 ladder
   step) — each named its own missing doc piece.

## The next session's first items

- The backend full recert (in flight at this writing — the expected
  4388: the 4377 + the 11 new rows).
- The corpus re-pin (backend 4388, badge 5810, the manifest
  P249/session_506) + the doc sweep + the poster.
- e2e:full (the 49th mobile-nav proof).
- The REGISTERED rows: the coverage ledger's WEB surface (the
  member panel), the logout access-token scoping design.
