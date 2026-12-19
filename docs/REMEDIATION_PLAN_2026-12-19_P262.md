# REMEDIATION_PLAN_2026-12-19_P262

**The wave's register:** the upstream pull (`d631aba2`) was the
owner's push of the session-528 log — docs-only, no new audits. This
session's honest wave is the **P261 certification's own disclosed
non-determinism**: the reminder-outbox full-suite flake that cost a
12-minute re-run and is a REAL contract violation at source, found
by reading the flake's mechanism rather than re-running until green.

**The dev/demo-posture family stays IGNORED** (the owner's standing
instruction — no z_sandbox env changes). Docker remains unavailable —
the NEXT z-mirror refresh stays REGISTERED as standing posture.

---

## The finding (validated at source — a real bug, not just a flake)

**P262 / the reminder sweep's false per-org isolation.** The
2026-12-19 full-suite run failed
`tests/gst/test_reminder_outbox_p186.py::TestThePartialFailure::test_org_b_failure_reports_failed_and_org_a_is_stamped`
(org A's `sent_at` evidence = 0 rows) while the module passes 12/12
in isolation and in the re-run. The mechanism:

1. The sweep iterates orgs in the order
   `core.list_organisation_ids(FALSE)` returns them — a `SETOF uuid`
   SQL function with **no ORDER BY** (verified live: a bare
   `SELECT o.id FROM core.organisation WHERE ...`); in a `--reuse-db`
   full-suite DB (hundreds of org rows from many suites), heap-scan
   order is non-deterministic run-to-run.
2. On a delivery failure the per-claim `except Exception` block
   **re-raises** (`raise` at `filing_reminder_service.py:352`) —
   the whole sweep dies mid-loop.
3. When the scan order puts org B before org A, org B's simulated
   SMTP failure aborts the sweep **before org A is ever swept** —
   org A's rows never stamp → the test's "org A's evidence survives
   org B's failure" assertion fails. It passed whenever A happened
   to come first — the module's own "the per-org isolation the audit
   asked for" was only ever order-luck.

**Cross-checked against the audit's own text** (2026-12-11 report 2,
M-05): "A later-org failure and retry repeats earlier successful
sends" — the audit's org-A/org-B scenario presumes A is swept before
B fails. The P186 plan's decision (3) ("the sweep **keeps iterating
orgs**; an org-B send failure raises past the per-org loop, the run
reports `failed` and exits non-zero through Celery's own retry
semantics") intended completion-with-failure-reporting; the shipped
`raise` delivers abort-without-completion. The fix restores the
intended semantics: **the failure is counted, logged (exception
stack), the org's remaining claims stay unstamped (the lease
recovers them), and the sweep continues to the next org; the counts
return `failed >= 1`; the Celery beat task's own retry semantics
(the next run) re-enter and re-claim the failed org's unstamped
leases.** The sweep no longer raises at all — the return dict's
`failed` count IS the error surface (the beat log sees it), which is
exactly what the P186 plan's decision (3) second sentence says ("the
run reports {...} and exits non-zero" is dropped in favour of the
already-specified `failed` key: the plan's own Returns contract
lists `failed` — "send errors — the retry re-enters, the succeeded
orgs dedupe").

**Honest note on the retry row:** the existing
`test_the_retry_dedupes_a_and_delivers_b` simulates the failed first
pass by *healthy-running* the sweep (A delivered, B unstamped by
hand) — unaffected by this change. The existing
`test_org_b_failure_reports_failed_and_org_a_is_stamped` currently
wraps the call in `pytest.raises(RuntimeError)` — that row's
`pytest.raises` harness was asserting the *bug's own shape*; the
fix removes the raise, so the row is updated to assert the new
contract (no raise, `failed >= 1`, A stamped, B unstamped) — a row
that NOW fails before the fix and passes after, i.e. the honest RED.

## The wave

**Wave A — the per-org isolation made real (TDD):**

- r1 **the determinism row (RED)**: org B's failure with the
  org-listing order FORCED to B-before-A (a `list_organisation_ids`
  seam-stub returning `[org_b.id, org_a.id]`) — the sweep must
  complete: org A stamped, org B unstamped, `failed == 1`, no raise.
  This row is red today (the sweep dies at B, A never stamped).
- r2 **the updated partial-failure row**: the existing
  `test_org_b_failure_reports_failed_and_org_a_is_stamped` loses
  its `pytest.raises(RuntimeError)` harness and asserts the
  completed-sweep contract: A stamped, B unstamped, `failed >= 1`,
  no exception.
- r3 **the no-raise regression row**: a sweep where EVERY org's
  delivery fails still returns a counts dict (`failed == n`, zero
  exceptions) — the sweep cannot die mid-loop, ever.
- r4 **the existing 11 rows unchanged** (idempotence, retry, lease,
  evidence, schema, regression families) — the fix must not disturb
  the P186 contract.

**The fix (one block, `filing_reminder_service.py`):** the
per-claim `except Exception` block drops its `raise`; the failure
stays counted + logged (`logger.exception`, the claim-stays-
unstamped lease note), the loop continues. The task seam
(`apps/gst/tasks.py`) unchanged — its docstring's "exits non-zero"
sentence is updated to the counts-are-the-surface wording.

**Wave B — the environment lesson pinned (docs only):** the
session-528 stale-web-server attach lesson (the recycled `next dev`
PID dying mid-e2e) is added to the sandbox skill's rebuild-lessons
section: verify the web server is *your* PID before launching e2e
(check `pgrep -f "next dev"` against the PID your start printed; if
"Another next dev server is already running" appeared, kill the
stale PID or remove `.next/dev/lock` first).

**Out of scope (REGISTERED forward, unchanged):** the NEXT
z-mirror refresh (standing — Docker unavailable).

## The certification bar

backend pytest (the +3 new rows ride the suite; the P186 module now
deterministic at any org order) · vitest 1343 · e2e:full 86 ·
tsc/eslint 0 · both mypy ratchets at their pins · ruff clean (bare
+ lint-scripts) · the corpus re-pin to P262 (manifest, CHANGELOG
3.99.95, the count sweep, the poster, the API guide's P262
Addendum, the sandbox skill's P262 lesson, the docker family,
session_530 + the completion report + the worklog).
