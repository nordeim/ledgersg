"""The GST app's housekeeping tasks.

P155 / audit 2's M-07 — the turnover monitor's task: the monthly beat
cadence (the table comment's own monthly snapshot cadence for
non-GST-registered businesses); P182 (audit 2's H-02, ADR-P182) — the
sweep now snapshots every unregistered org's STATUTORY basis: the
completed calendar year's taxable turnover (capital-asset-excluded,
the strict > S$1M IRAS retrospective test) + the declared evidenced
forecast + the informational run-rate. Idempotent via the
UNIQUE(org_id, snapshot_date) upsert; the DB audit trigger
(``trg_audit_threshold_snapshot``) lands the audit row — the snapshot
is compliance evidence, its trail is statutory.

P176 / audit 2's I-04 — the filing-due reminder task: the daily beat
cadence that emails the org's filing-capable members when an unfiled
return hits a milestone day (D-14 / D-3 / first-overdue — the
stateless dedup; the service owns the doctrine).

Both seeded by ``scripts/seed_beat_tasks.py``. The tasks themselves
carry no business logic — the services own the doctrine (the P102
PDPA precedent).
"""

from __future__ import annotations

import logging

from celery import shared_task

logger = logging.getLogger("ledgersg.gst")


@shared_task
def record_turnover_snapshots() -> int:
    """Snapshot every non-registered org's turnover (the beat sweep).

    Returns the recorded count for the beat log. A re-run on the same
    day updates in place (the upsert) — safe to re-fire.
    """
    from apps.gst.services.turnover_monitor_service import (
        record_all_org_snapshots,
    )

    recorded = record_all_org_snapshots()
    logger.info("record_turnover_snapshots: recorded=%s", recorded)
    return recorded


@shared_task
def send_filing_due_reminders() -> dict[str, int]:
    """P176 / audit 2's I-04: the filing-due reminder sweep (daily).

    The proactive half of the P160 late-flag pair: emails the org's
    filing-capable members when an unfiled return hits a milestone day
    (D-14 the fortnight warning, D-3 the final warning, D-1-overdue
    the first overdue day — the outbox dedup, the P186 doctrine). The
    service owns the doctrine (the P102 precedent); this task is the
    beat-facing seam. Seeded daily by ``scripts/seed_beat_tasks.py`` as
    the gst-filing-reminder-sweep PeriodicTask. P262: a failing org's
    send is counted in the return's ``failed`` key (the beat log's own
    surface) — the sweep never raises mid-loop; the next run's lease
    re-claims the failed org's unstamped rows.
    """
    from apps.gst.services.filing_reminder_service import (
        send_filing_due_reminders as _sweep,
    )

    return _sweep()
