"""
P14/H-3 — the GST period lock.

A FILED (or AMENDED) GST return fixes the statutory figures for its
period: once filed, no posting may change the ledger basis inside that
period. This module provides the shared guard used by the DIRECT posting
paths (document approve/void, manual journal creation). The payment-void
path is covered TRANSITIVELY: its reversal entry posts through
JournalService.create_entry, which enforces the lock on the reversal
date (today, or the original entry's date in the no-open-period
fallback) — PaymentService.void does not call the guard itself (P16/B12:
this docstring previously claimed it did).

Design note: the lock is DERIVED (a runtime check against FILED/AMENDED
returns covering the date) rather than a persisted flag — no schema
change, no enum churn, and it stays correct for backdated filings.

P121 (v1.2.22, audit 2's H-04 — the registered P15 hardening item,
LANDED): this guard is the FIRST line of defence (the typed 409 fires
before any DB write); the storage backstop is the §11f DB trigger —
core.enforce_gst_period_lock() on journal.line (BEFORE INSERT OR
UPDATE) and journal.entry (BEFORE UPDATE OF entry_date, org_id) — so
a writer that skips this guard (a shell, a migration, a future
service) is still refused at the DB level. The trigger's privileged
override seam is the session GUC PAIR ledgersg.period_lock_override='on'
+ ledgersg.period_lock_override_ticket='<ref>' (the §11e bypass
pattern). Two legitimate setters exist: the operator's maintenance /
voluntary-disclosure session (the documented path), and ONE application
seam — the amend lane's statutory reversal (P314) arms the pair with an
``amend:<return>:<reason>`` ticket inside its own block and DISARMS it
at the block's end (P316/C1: SET LOCAL outlives a savepoint release, so
an armed pair must never survive the seam). Every armed write lands a
PERIOD_LOCK_OVERRIDE audit row (P131) — a correction and a misuse are
distinguishable by record. (P339/C1: this docstring previously claimed
the application layer NEVER set the GUC — untrue since P314.)

P131 (v1.2.27, audit 2's M-03 — the override's alerting seam, LANDED):
the override is now an ATTRIBUTED, EVIDENCED path — the operator
contract is the GUC PAIR (both session-level; the one application
setter is the P314 amend seam — see the P121 note above):

    SET ledgersg.period_lock_override = 'on';
    SET ledgersg.period_lock_override_ticket = '<ticket>';

- The TICKET gate (fail-closed): an override session without a
  non-empty ticket reference is REFUSED at the trigger — an
  unattributable override never reaches the ledger.
- The EVIDENCE emission: audit.period_lock_override_evidence() (the
  AFTER trigger pair on journal.line/journal.entry) emits a dedicated
  PERIOD_LOCK_OVERRIDE audit.event_log row for every written row —
  org-anchored on the journal entry, the ticket + the write facts in
  new_data — so a legitimate correction and a misuse are
  distinguishable BY RECORD (the audit's exact remedy). The rows
  surface org-scoped in the audit-log API/UI.
"""

from datetime import date
from uuid import UUID

from apps.core.models import GSTReturn
from common.exceptions import ValidationError


def assert_not_gst_locked(
    org_id: UUID, the_date: date, exclude_return_id: UUID | None = None
) -> None:
    """Refuse (ValidationError) when a FILED/AMENDED GST return covers
    the_date for this organisation.

    The error is a 409-grade contract violation surfaced through the
    typed envelope: corrections to a filed period go through the F5
    amendment flow / IRAS voluntary disclosure, never back-posting.

    ``exclude_return_id`` (P314/A2): the amend seam's OWN statutory
    reversal passes the return being amended — that row's own covering
    window is BY DEFINITION the window being corrected (its lock must
    never block its own reversal; every other covering row still
    refuses the date).
    """
    locked = GSTReturn.objects.filter(
        org_id=org_id,
        status__in=("FILED", "AMENDED"),
        period_start__lte=the_date,
        period_end__gte=the_date,
    )
    if exclude_return_id is not None:
        locked = locked.exclude(id=exclude_return_id)
    is_locked = locked.exists()

    if is_locked:
        raise ValidationError(
            f"The period containing {the_date} is GST-locked: an F5 return "
            "covering it has already been filed. Corrections must go through "
            "the F5 amendment flow, not back-dated postings."
        )
