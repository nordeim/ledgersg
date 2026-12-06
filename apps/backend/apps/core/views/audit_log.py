"""P105/B — the audit-log read view (the first reader of audit.event_log).

``GET /api/v1/{org_id}/audit-log/`` — IsOrgMember + can_manage_org
(the governance gate: the trail carries user emails, IP addresses,
request paths — the manager-scoped read is the honest cut, the
breach-log write's own posture). The P24 pagination contract rides
the view (``?limit=N&offset=M`` → the ``results``/``count``/``next``/
``previous`` envelope; limit absent = the unpaginated
``{results, count}``). Filters: ``?action=`` and ``?entity_table=``.

No write path exists on this surface (the trail is append-only — the
immutability doctrine); the service is a pure read and emits no
audit row of its own.
"""

from __future__ import annotations

import logging

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.core.permissions import IsOrgMember
from apps.core.serializers.audit_log import AuditEventSerializer
from apps.invoicing.views import require_permission  # the shared role-flag gate
from common.views import wrap_response

logger = logging.getLogger(__name__)


class AuditLogListView(APIView):
    """The org's audit trail (the governance read console)."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request, org_id: str) -> Response:
        from apps.core.services import audit_read_service
        from common.pagination import page_envelope, parse_limit_offset

        require_permission(request, "can_manage_org")

        limit, offset = parse_limit_offset(request)
        rows, total = audit_read_service.list_events(
            org_id,
            action=request.query_params.get("action") or None,
            entity_table=request.query_params.get("entity_table") or None,
            limit=limit,
            offset=offset,
        )
        data = [AuditEventSerializer(row).data for row in rows]
        if limit is None:
            # The P24 back-compat contract: no limit -> {results, count}
            return Response({"results": data, "count": total})
        return page_envelope(request, limit, offset, data, total)
