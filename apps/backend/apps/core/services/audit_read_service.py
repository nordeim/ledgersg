"""P105/B — the audit-log read service (the FIRST reader of audit.event_log).

The P104 report's forward-register item ("the user-session/audit read
surface"): ``audit.event_log`` is written everywhere (the SECURITY
DEFINER ``append_event`` writer, the table triggers, the service
emission sites) and read NOWHERE — the org operator had no surface to
see the trail. This module is that read: the org-scoped newest-first
query with the P24 pagination semantics.

The scoping posture:

- The §17 SELECT policy already scopes org reads
  (``org_id = core.current_org_id()``); the service's explicit
  ``filter(org_id=...)`` is the defense-in-depth layer (the P85
  doctrine: RLS defends against app query bugs — the app filters too).
- NULL-org rows (the pre-org LOGIN/LOGOUT emissions) are excluded by
  the org filter by construction — the NULL branch of the SELECT
  policy only serves the no-context path, never an org-scoped read.
- The read is a pure read: no writes, no audit emission (reading the
  trail is not an audited event; the §9 vocabulary stays untouched).

The pagination doctrine (P24): ``limit`` absent = the full matching
set (the unpaginated {results, count} envelope — the byte-identical
back-compat contract every list endpoint honours); ``limit`` present =
the slice + ``count`` as the TOTAL matching rows. The deterministic
total order is ``-id`` (the BIGSERIAL monotonic with insert order —
the pagination doctrine's unique tiebreaker; ``created_at`` alone is
not unique across rapid emissions).
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from apps.core.models import AuditEventLog

if TYPE_CHECKING:
    import uuid

    from django.db.models import QuerySet

logger = logging.getLogger(__name__)


def list_events(
    org_id: uuid.UUID,
    action: str | None = None,
    entity_table: str | None = None,
    limit: int | None = None,
    offset: int = 0,
) -> tuple[QuerySet[AuditEventLog], int]:
    """The org-scoped newest-first audit read (the governance surface).

    Returns ``(page_queryset, total)`` — the caller serialises the page
    and builds the envelope; ``total`` is the TOTAL matching count (the
    P24 semantic: the pager pages on it), not the page size.

    Args:
        org_id: the org whose trail is read (RLS scopes it; the filter
            is the defense-in-depth layer).
        action: the optional action filter (e.g. ``APPROVE``).
        entity_table: the optional entity-table filter (e.g. ``document``).
        limit: the optional page size — ``None`` returns the full set.
        offset: the page offset (meaningful only with ``limit``).

    """
    queryset = AuditEventLog.objects.filter(org_id=org_id).select_related("user").order_by("-id")
    if action:
        queryset = queryset.filter(action=action)
    if entity_table:
        queryset = queryset.filter(entity_table=entity_table)

    total = queryset.count()
    if limit is not None:
        queryset = queryset[offset : offset + limit]
    return queryset, total
