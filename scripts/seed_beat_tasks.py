#!/usr/bin/env python3
"""P81 — the Peppol housekeeping beat-task seeder.

The P81 context (audit report 2's F-02, verified in source): the repo's
Celery beat uses django-celery-beat's DatabaseScheduler
(config/settings/base.py: CELERY_BEAT_SCHEDULER), which schedules
NOTHING unless PeriodicTask rows exist — and no code, script, or doc
ever created them. The four peppol tasks (transmit / retry /
check_status / cleanup) existed but only the first two were ever
enqueued (per-send, by the service); the status poll and the cleanup
depended on rows nobody seeded, and the overdue-marking sweep (the
document state machine's OVERDUE branch) had no producer at all.

This script seeds the three HOUSEKEEPING rows idempotently (safe to
re-run; safe to include in a bootstrap):

    peppol-status-poll-sweep   — every 15 minutes: poll every
                                 TRANSMITTING log whose AP message id is
                                 known (the per-message poll the service
                                 also dispatches at +60s; this sweep is
                                 the backstop for missed/lost ETAs).
    peppol-transmission-cleanup — daily: the 90-day stale non-final-log
                                 cleanup (PENDING/TRANSMITTING/FAILED only;
                                 DELIVERED/REJECTED are the 5-year retention
                                 evidence and are never deleted), all orgs.
    peppol-overdue-sweep       — daily: mark APPROVED documents past
                                 their due date OVERDUE (the state
                                 machine's own transition; audit F-10).

Usage (from apps/backend, the venv python):

    .venv/bin/python ../../scripts/seed_beat_tasks.py            # seed
    .venv/bin/python ../../scripts/seed_beat_tasks.py --dry-run   # inspect

The per-message status polls (the +60s dispatch the transmission
service enqueues after a 201) need no beat row — they are one-shot
apply_async calls.
"""

from __future__ import annotations

import os
import sys

# the backend's Django settings (run from apps/backend; the script
# resolves the repo layout itself)
BACKEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "backend")
sys.path.insert(0, os.path.abspath(BACKEND_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

import django  # noqa: E402

django.setup()

from django_celery_beat.models import IntervalSchedule, PeriodicTask  # noqa: E402

# (name, task, every, period, description)
THE_TASKS = [
    (
        "peppol-status-poll-sweep",
        "apps.peppol.tasks.sweep_transmitting_logs_task",
        15,
        "minutes",
        "P81: poll every in-flight (TRANSMITTING) transmission whose AP "
        "message id is known — the backstop for the per-message +60s "
        "dispatches (audit F-02: nothing ever polled).",
    ),
    (
        "peppol-transmission-cleanup",
        "apps.peppol.tasks.cleanup_old_transmission_logs_task",
        24 * 60,
        "minutes",
        "P81: the 90-day stale non-final-log cleanup (PENDING / "
        "TRANSMITTING / FAILED only -- the P174 all-orgs dispatch; "
        "DELIVERED/REJECTED are the 5-year retention evidence and are "
        "never deleted).",
    ),
    (
        "peppol-overdue-sweep",
        "apps.peppol.tasks.mark_overdue_documents_task",
        24 * 60,
        "minutes",
        "P81: mark APPROVED documents past their due date OVERDUE — the "
        "state machine's own transition, unreachable pre-P81 (audit "
        "F-10: no task ever produced OVERDUE).",
    ),
    (
        "pdpa-token-purge",
        "apps.core.tasks.purge_expired_pdpa_tokens",
        24 * 60,
        "minutes",
        "P102/M-03: the retention purge — password_reset_token + "
        "email_verification_token rows expired more than 30 days past "
        "are deleted daily (the first enforced purpose-expiry row of "
        "docs/PDPA_RETENTION_MATRIX.md; the SECURITY DEFINER "
        "core.purge_expired_pdpa_tokens is the only DELETE path).",
    ),
    (
        "peppol-ack-sla-sweep",
        "apps.peppol.tasks.sweep_ack_overdue",
        24 * 60,
        "minutes",
        "P103/M-08: the IRAS-ack SLA alert — DELIVERED transmissions "
        "left un-acked past the 3-day floor are counted per org daily "
        "and logged (the beat log is the alert surface; the exception "
        "queue at /peppol/exception-queue/ is the read surface).",
    ),
    (
        "pdpa-breach-clock-sweep",
        "apps.core.tasks.sweep_breach_clocks",
        24 * 60,
        "minutes",
        "P107 (audit 1's M-07): the PDPA s26D notification-clock alert — "
        "notifiable breaches left UNNOTIFIED past their statutory "
        "deadline are counted per org daily and logged (the beat log "
        "is the alert surface; the breach console at "
        "/settings is the read surface).",
    ),
    (
        "breach-corpus-sweep",
        "apps.core.tasks.sweep_breach_corpus",
        24 * 60,
        "minutes",
        "P137 (audit 2's H-02, the second leg): the breach-corpus alert "
        "sweep — every not-yet-alerted user whose email hits the "
        "configured corpus gets the security-alert email ONCE (the "
        "once-stamp dedups; the missing-corpus posture is the quiet "
        "zero — screening off is the disclosed availability doctrine).",
    ),
    (
        "turnover-snapshot-sweep",
        "apps.gst.tasks.record_turnover_snapshots",
        30,
        "days",
        "P155 (audit 2's M-07): the GST-registration turnover monitor's "
        "monthly cadence — every non-registered org's rolling 12-month "
        "taxable turnover is snapshotted against the IRAS S$1M "
        "compulsory-registration threshold (the upsert on "
        "UNIQUE(org_id, snapshot_date) makes re-runs idempotent; the DB "
        "audit trigger lands the compliance-evidence row).",
    ),
    (
        "gst-filing-reminder-sweep",
        "apps.gst.tasks.send_filing_due_reminders",
        24 * 60,
        "minutes",
        "P176 (audit 2's I-04): the filing-due reminder's daily cadence — "
        "every org's unfiled returns hitting a MILESTONE day (D-14 the "
        "fortnight warning, D-3 the final warning, D-1-overdue the first "
        "overdue day — the stateless dedup, no stored stamp) email the "
        "org's filing-capable members (all orgs: a deactivation is an "
        "operational state, not a data freeze; the late flag and the "
        "dashboard banner remain the read surface; IRAS assesses the "
        "penalties).",
    ),
]


def seed(dry_run: bool = False) -> int:
    created = 0
    for name, task, every, period, description in THE_TASKS:
        if PeriodicTask.objects.filter(name=name).exists():
            print(f"[seed-beat] exists: {name}")
            continue
        if dry_run:
            print(f"[seed-beat] would create: {name} ({task} every {every} {period})")
            continue
        schedule, _ = IntervalSchedule.objects.get_or_create(
            every=every, period=getattr(IntervalSchedule, period.upper(), IntervalSchedule.MINUTES)
        )
        PeriodicTask.objects.create(
            name=name,
            task=task,
            interval=schedule,
            description=description,
            enabled=True,
        )
        print(f"[seed-beat] created: {name} -> {task} every {every} {period}")
        created += 1
    return created


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    n = seed(dry_run=dry)
    print(f"[seed-beat] {'dry-run complete' if dry else 'done'} — {n} created, "
          f"{len(THE_TASKS) - n} already present")
