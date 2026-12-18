# Session 502b — the remediator's walk: P245, the settlement cash/GL linkage wave

The owner's `docs/session_502.md` carries the session-501 transcript;
this file records the session-502 remediator's walk (the P245 wave).

## The walk

1. **The P244 validation**: the tree stood at the certified P244
   state (`1ed58192` — pytest 4370/4370 exit 0, vitest 1318, e2e 86);
   the pull brought only the owner's session log + the completion
   report. The services were live (no recycle).
2. **The P245 scope decision** (ADR-P245-0): the register's
   settlement row — the audit reports' LSG16-M03/M03/LSG18-M03 cash
   half (the direct continuation of the P239/P242/P243 settlement
   family). The plan:
   `docs/REMEDIATION_PLAN_2026-12-18_P245.md`.
3. **TDD RED**: `tests/gst/test_settlement_cash_linkage_p245.py` —
   7 rows (a1 the rung's DDL; a2 the legacy DECLARED_SETTLED
   posture; b1-b5 the link seam's accept + the typed-refusal family;
   c1 the position's cash arm with the unlinked/unmatched figures).
4. **THE v1.2.84 RUNG**: the linked-evidence column family (the
   nullable FK trio + the at-most-one CHECK + the three
   duplicate-cash-reuse partial uniques) + the append-only trigger's
   linkage carve-out — the design collision the RED run surfaced:
   the P239 append-only trigger refuses ANY UPDATE beside the
   POSTED→REVERSED flip, so the linkage needed its own DDL
   carve-out (the status-unchanged linked_* attachment; the declared
   figures stay frozen).
5. **The seams**: `link_cash_evidence` (the audit's own validation
   order — the one-only discipline, the reversal discipline, the
   org-scoped existence guard, the currency guard, then the reuse
   refusal; the identical re-link idempotent) + the position read's
   cash arm.
6. **The fixture lessons**: the chk_box8_net derived-box identity
   (box8 = box6 - box7), the PAYMENT/REFUND vocabulary, the actor
   threading, the Payment/Contact/BankAccount/Account FK chain with
   the chk_code_format numeric code, and the audit-append_event
   lesson (the P239 family writes no separate Python audit event —
   the allocation row IS the evidence).
7. **GREEN**: 7/7 rows; all four gates clean; the corpus re-pin (43
   pins + the counts 4377/1318/86 badge 5781) + all 15 corpus-gate
   modules green.
8. **The doc ring**: CHANGELOG 3.99.78, the API guide 3.99.50 (the
   link-cash endpoint + the typed-refusal family), the version
   cells, DEPLOYMENT §13's v1.2.84 ladder step, the poster's
   figures/tiles/fallbacks, the z-refresh summary's P245 entry.
9. **The deliverables**: six screenshots (2883-2888, all verified
   non-blank — the mobile-nav surface among them), the .env.example
   zero-drift sweep.

## The next session's first items

- The final full-suite pytest certification at the clean P245 tree
  (every module + gate verified green individually).
- e2e:full (the 45th mobile-nav proof) — in flight at this writing.
- The docker/ z-mirror's in-container verification.
- The three REGISTERED rows: the InvoiceNow purchases/C5 wave
  (H03), the web UI surfaces trio (the settlement UI now has the
  cash arm to surface), the logout scoping design.
