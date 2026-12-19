# REMEDIATION_PLAN_2026-12-19_P257

**The wave's register:** the P256 plan's REGISTERED follow-ons, each
re-validated at source this session (the standing doctrine: no row
enters a wave without a fresh source check). The pull brought only
`docs/session_519.md` (the owner's own log of session 518's push) —
no new audit reports, no owner commits: the P256 tree stands as
pushed (`7965c794`).

**Re-read inputs:** `docs/REMEDIATION_PLAN_2026-12-19_P256.md` (the
REGISTERED rows at lines 13, 100, 147, 159, 165, 170, 174, 224),
`docs/P256_session518_completion_report.md`, report 7's H1/H2, report
4's MFA-01, report 2's LSG19-M07 (line 281), report 2's H03 arm, and
report 1's supply-type row (lines 165/171).

**The dev/demo-posture family stays IGNORED** (the owner's standing
instruction — no z_sandbox env changes).

---

## The validated rows (this session's own source checks)

### A — `LSG19-H03`'s actual-filing-date arm (report 7 H3 / report 2's H03 tail): the coverage deadline's statutory rule

**VALIDATED AT SOURCE:** `_earlier_of()` at
`coverage_service.py:70-73` — the automatic arm takes
`min(doc.due_date, gst_return.filing_due_date)` (line 172) and the
manual arm takes `min(document_date, filing_due_date)` (line 303).
NEITHER arm consults the return's **actual filing date**. IRAS's rule
(the primary guidance report 2 fetched): the submission deadline is
the earlier of **the date the relevant GST return is actually filed**
and **its filing due date**. Report 2's live evidence: a Q4-2026
return with filing due 2027-01-31 stored a 2026-11-15 declaration's
deadline as **2026-11-15** — the doc date, not the filing dates.

**The fix (this wave):** a shared `_coverage_deadline()` helper —
`min(gst_return.filed_at.date() if filed else filing_due_date,
filing_due_date)`; the `filed_at` stamp exists on the model
(`gst_return.py:259`, set at the file seam `return_service.py:2420`).
The automatic arm passes the return; the manual arm passes it too
(the doc-due fallback stays as the *pre-file* estimate the audits'
oracle tests describe: pre-filing the deadline reads the honest
estimate, at/after filing it re-materialises to the statutory pair).
The stored rows re-materialise on the F5 compute seam (the P256
wiring already rebuilds the period's rows at compute/file time — the
re-file path lands the corrected deadlines).

**Oracle rows (the audits' own ask):** early-filed (deadline = the
actual filing date), on-time (deadline = filing_due), late-filed
(deadline = filing_due — the earlier-of pair), pre-filing manual
declaration (the doc-date estimate), post-filing rebuild (the
statutory pair).

### B — report 7's H2 + LSG19-M07: the F7 calendar anniversary + the race fallback's fingerprint

**VALIDATED AT SOURCE (H2):** `return_service.py:2682-2684` —
`window_close = period_end + timedelta(days=F7_CORRECTION_WINDOW_YEARS * 365)`
(1825 days). The IRAS worked example: a period ending 31 Dec 2023
carries the last correction date **31 Dec 2028** (the calendar
anniversary); 1825 days yields **29 Dec 2028** — the boundary test
family mirrors the same constant. AND the `request_f7` path
(`return_service.py:2734+`) carries **NO five-year check** — only the
amendment flow gates on the window.

**The fix (this wave):** one shared `_f7_correction_window_close(period_end)
-> date` helper (`period_end.replace(year=+5)` with the Feb-29 →
Feb-28 normalization — the calendar anniversary, leap-day honest);
`amend_return` and `request_f7` both gate on it (the audits' "one
calendar-based policy shared by amendment, request and finalization"
— the finalization arm rides the F5 file seam's own FILED-state
check, unchanged this wave). Boundary rows: the 29/30/31-Dec and
1-Jan edges with **independent expected dates** (the audits' ask),
a leap-day period (29 Feb 2024 → 28 Feb 2029), and a request raised
on the anniversary day itself.

**VALIDATED AT SOURCE (M07):** `return_service.py:4436-4439` — the
`IntegrityError` race fallback does `raced = ...filter(idempotency_key=...).first();
if raced is not None: return raced` — **no fingerprint comparison**,
while the normal replay path (line 4210-4231) refuses a changed
payload with the typed `idempotency_payload_mismatch`. A raced
duplicate with a DIFFERENT payload answers the winner's row as if
it were the replay.

**The fix (this wave):** the fallback computes the same
`_allocation_request_hash(...)` and applies the same
`request_hash`-mismatch refusal before returning `raced`.

### C — report 1's supply-type classification row: the ledger's honest box-level view

**VALIDATED AT SOURCE:** `_supply_type(net_gst)` at
`coverage_service.py:94-101` — any zero-tax document reads
`ZERO_RATED` regardless of the document's own tax treatment (an
ES/OS/RS — exempt/out-of-scope/zero-rated-by-treaty — all collapse
into one label; report 1 line 165 names it). The IRAS coverage
statement's box view distinguishes them.

**The decision (this wave, per the P256 plan's own REGISTERED
note):** the ledger's `supply_type` gains the document's own
supply-class derivation — the `InvoiceDocument`'s line-level tax
codes map to the IRAS vocabulary (SR/ES/OS/RS → the house
STANDARD_RATED / EXEMPT / OUT_OF_SCOPE / ZERO_RATED quartet, the
model's own `supply_class` vocabulary the current docstring names).
A document with no per-line tax code falls back to the honest
`net_gst > 0 → STANDARD_RATED else ZERO_RATED` shape (no invented
classification). The `_supply_type` signature widens to take the
document (the classification is a document-level read, not an
amount-level one).

### D — the two documentation/policy rows (no code, the audits' own ask)

- **MFA-01 / report 7 M5 (the step-up clock-tolerance parity):**
  VALIDATED at source — the enrollment-confirm, login, and step-up
  verify paths ALL call the shared `_matched_counter` (±1 step, the
  same tolerance) at `mfa_service.py:724/900/1009`. The audit's
  concern ("login and step-up differ on clock tolerance") does not
  reproduce at this tree: the tolerance is structurally shared. The
  honest remedy is the DOCUMENTED policy row — the mfa_service's
  module docstring gains the one-clock-tolerance note (the P253
  family's own documentation seam), and the API guide's MFA section
  states it. No behavior change.
- **The migration-runner assurance family (report 7 C1/H1):** the
  apply scripts' append_event drift — the P249 upgraded-vs-fresh
  routine difference — is a schema-adjacent family with its own
  acceptance gate (the report's named fix: include the routine
  replacement in the rung script + the normalized-definition
  assertion). REGISTERED for the P258 planning as its own wave (the
  report's own acceptance bar demands fresh+upgraded dual-DB
  fixtures — not a same-wave rider). The `filing_break_glass` seam's
  family rides with it.

---

## The waves

- **Wave A** (H03 tail): the coverage deadline's actual-filing-date
  arm — `_coverage_deadline()` shared helper, both arms, the five
  oracle rows (RED-first: the current code stores the doc-date
  deadline — each row fails against the statutory expectation).
- **Wave B** (H2 + M07): the F7 calendar anniversary (the shared
  `_f7_correction_window_close`, both entry points, the leap-day +
  Dec/Jan boundary rows) + the race fallback's fingerprint check
  (the mismatched-payload race answers the typed refusal).
- **Wave C** (supply-type): the document-level classification
  (the quartet vocabulary + the amount fallback), the ES/OS rows.
- **Wave D** (documentation): the MFA clock-tolerance policy note +
  the API guide's MFA section row.

**Out of scope this wave (REGISTERED for P258+):** the
migration-runner assurance family (its own dual-DB acceptance gate);
the DB-level settlement composite-FK backstops (the schema-family
decision the P256 plan names); the NEXT z-mirror refresh (standing
— Docker unavailable in the authoring sandbox).

## The certification bar

backend pytest (the new rows ride the suite — the count moves
honestly) · vitest 1343 · tsc/eslint 0 · e2e:full 86 · both mypy
ratchets at their pins (3432 tests / 0 product — the new test rows
must not drift the tests pin; if the wave adds annotated sites the
p112 freeze moves in-step) · the corpus re-pin to P257 (manifest,
CHANGELOG 3.99.90, README/AGENTS/PAD/CLAUDE cells, poster, API
guide, sandbox skill, docker family, session_520 + completion
report + worklog).
