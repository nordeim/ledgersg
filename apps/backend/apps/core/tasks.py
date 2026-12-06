"""P102/M-03 — the PDPA housekeeping tasks.

The retention purge (the first enforced purpose-expiry row of
docs/PDPA_RETENTION_MATRIX.md): the P101 capability token rows
(``core.password_reset_token`` + ``core.email_verification_token``)
retained forever pre-P102 — records-not-rows for LIVE rows, but nothing
ever swept the dead ones. ``purge_expired_pdpa_tokens`` runs daily
through Celery beat (seeded by scripts/seed_beat_tasks.py) and deletes
rows expired more than ``PURGE_GRACE_DAYS`` past — a service constant
(the domain rule, the P100 numbering doctrine), 30 days: long enough
for any operational look-back on a token that expired unclaimed, short
enough that the privacy hygiene is real.

The DELETE itself runs through the SECURITY DEFINER function
``core.purge_expired_pdpa_tokens`` (the §19 append_event precedent):
the runtime role can never DELETE capability rows directly — the token
tables carry no DELETE policy by design.
"""

from __future__ import annotations

import logging

from celery import shared_task
from django.db import connection

logger = logging.getLogger("ledgersg.pdpa")

# The purpose-expiry grace window (docs/PDPA_RETENTION_MATRIX.md row 1):
# a capability row expired more than this many days past is purged.
PURGE_GRACE_DAYS = 30


@shared_task
def purge_expired_pdpa_tokens() -> int:
    """Purge capability-token rows past the retention grace window.

    Idempotent by construction (a re-run deletes nothing new). Returns
    the deleted-row count for the beat log.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT core.purge_expired_pdpa_tokens(%s)",
            [PURGE_GRACE_DAYS],
        )
        deleted = int(cursor.fetchone()[0])
    if deleted:
        logger.info(
            "PDPA token purge: %d capability rows past the %d-day grace window",
            deleted,
            PURGE_GRACE_DAYS,
        )
    return deleted
