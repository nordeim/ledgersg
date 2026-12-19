Session 520 — the P257 wave (the REGISTERED families' remediation).

The upstream pull (`d0564123`) brought only `docs/session_519.md` —
the owner's own log of session 518's push. No new audit reports, no
code changes: the P256 tree stood as pushed. This session's wave is
therefore the P256 plan's own REGISTERED follow-ons, re-validated at
source before entering the plan.

**The re-validation register (each row checked at the tree):**

1. The coverage deadline's actual-filing-date arm — CONFIRMED (the
   two arms take the doc's own dates; neither consults `filed_at`).
2. The F7 1825-day window — CONFIRMED (and `request_f7` carries NO
   window gate at all).
3. The MFA step-up tolerance — **already structurally shared** (all
   three verify arms call `_matched_counter`); the honest remedy is
   the documented policy note, not code.
4. The race fallback's fingerprint — CONFIRMED (the fallback returns
   the raced row unconditionally).

**The three TDD waves (14 rows, all RED-first GREEN):**

- **Wave A** — `_coverage_deadline()` (the statutory pair: the
  earlier of the return's actual filing date and its filing due
  date; pre-filing keeps the doc-date estimate);
  `tests/peppol/test_coverage_deadline_p257.py` 5 rows.
- **Wave B** — `_f7_correction_window_close()` (the calendar
  anniversary, 29-Feb → 28-Feb) gating both `amend_return` and
  `request_f7`; the race fallback's fingerprint via the extracted
  `_race_fallback_answer` seam;
  `tests/gst/test_f7_calendar_and_race_p257.py` 5 rows; the P244
  boundary fixture moved to the calendar doctrine in-step.
- **Wave C** — the document-level supply-type quartet
  (`tests/peppol/test_supply_type_p257.py` 4 rows).
- **Wave D** — the MFA tolerance policy note (mfa_service
  docstring + the API guide's P257 Addendum).

**The environment:** redis + web restarted (the recycle took both;
the backend and PG data survived). The full certification:
backend 4471/4471 · vitest 1343/1343 · tsc/eslint 0 · both mypy
ratchets at their pins (the wave's own +3/+1 findings caught by the
COLD runs and honestly narrowed) · all corpus gates · the
mobile-nav discipline live-verified at 375px again · 6 screenshots.

The corpus re-pin to P257 landed across every surface; the
completion report carries the final counts.
