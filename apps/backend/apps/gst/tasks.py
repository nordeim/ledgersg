"""P155 / audit 2's M-07 — the turnover monitor's housekeeping task.

The monthly beat cadence (the table comment's own "Monthly snapshot of
rolling turnover for non-GST-registered businesses"): the sweep
snapshots every unregistered org's rolling 12-month taxable turnover
against the IRAS S$1M compulsory-registration threshold. Idempotent via
the UNIQUE(org_id, snapshot_date) upsert; the DB audit trigger
(``trg_audit_threshold_snapshot``) lands the audit row — the snapshot
is compliance evidence, its trail is statutory.

Seeded monthly by ``scripts/seed_beat_tasks.py`` (the pdpa-token-purge
row pattern; 30 days via IntervalSchedule — the documented cadence the
seeder's vocabulary supports). The task itself carries no business
logic — the service owns the doctrine (the P102 PDPA precedent).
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
