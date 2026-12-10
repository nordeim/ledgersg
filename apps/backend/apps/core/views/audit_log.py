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

P107/B — ``GET /api/v1/{org_id}/audit-log/export/``: the CSV export
half (the DPO's investigation pack, SHA-256-anchored — the trailer
carries the row count + the digest of the canonical body).
"""

from __future__ import annotations

import csv
import hashlib
import io
import logging
from typing import TYPE_CHECKING

from django.conf import settings
from django.http import HttpResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.core.models import AppUser, AuditEventLog
from apps.core.permissions import IsOrgMember
from apps.core.serializers.audit_log import AuditEventSerializer
from apps.invoicing.views import require_permission  # the shared role-flag gate
from common.views import wrap_response

if TYPE_CHECKING:
    from uuid import UUID

    from rest_framework.request import Request

logger = logging.getLogger(__name__)


class AuditLogListView(APIView):
    """The org's audit trail (the governance read console)."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> HttpResponse:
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

        # P127/H-05 (audit report 2): the host-level changed_fields
        # disclosure window. The audit-log read surface is the FIRST
        # (and only) web reader of audit.event_log, so it carries the
        # cutoff in BOTH envelope shapes — `page_envelope`'s P26/BE-M4
        # `extra` hook is additive (every other caller byte-identical);
        # unset (None) = full coverage = no disclosure. The CSV export
        # stays byte-identical: a leading comment line would break
        # strict CSV consumers, so the disclosure lives here, in the
        # UI banner, and in the docs.
        cutoff = getattr(settings, "AUDIT_CHANGED_FIELDS_FROM", None)
        if limit is None:
            # The P24 back-compat contract: no limit -> {results, count}
            return Response(
                {"results": data, "count": total,
                 "field_level_deltas_from": cutoff}
            )
        return page_envelope(
            request, limit, offset, data, total,
            extra={"field_level_deltas_from": cutoff},
        )


# ---------------------------------------------------------------------------
# P107/B — the audit-log CSV export (the P105 forward register's
# "audit-log export/digest surface")
# ---------------------------------------------------------------------------

# The honest bound: the export renders the FULL filtered set in one
# response — beyond this the pager (GET /audit-log/?limit=) stays the
# surface for larger walks. A domain bound, not a knob (the P100
# numbering doctrine).
AUDIT_EXPORT_MAX_ROWS = 10_000

_EXPORT_FIELDS = [
    "id",
    "action",
    "entity_schema",
    "entity_table",
    "entity_id",
    "actor_email",
    "changed_fields",
    "ip_address",
    "user_agent",
    "request_path",
    "old_data",
    "new_data",
    "created_at",
]


def _csv_value(row: AuditEventLog, field: str) -> str:
    """Render one cell (the deterministic, single-line coercion)."""
    if field == "actor_email":
        user = getattr(row, "user", None)
        return user.email if user else ""
    value = getattr(row, field)
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return ",".join(str(item) for item in value)
    return str(value)


class AuditLogExportView(APIView):
    """P107/B — the governance export: the DPO's investigation pack.

    ``GET /orgs/{org}/audit-log/export/`` — IsOrgMember +
    can_manage_org (the list view's own governance gate: the trail
    carries user emails, IP addresses, request paths), the same
    ``action`` / ``entity_table`` filters, ``text/csv`` with the
    attachment disposition.

    The trailer carries the tamper-evidence anchor (the P102
    subject-access doctrine): the row count + the SHA-256 digest of
    the canonical CSV body (the header + data rows, newline-joined,
    UTF-8) — an export is verifiable against a later re-run.

    The export is a read: no audit emission of its own (the P105 read
    doctrine — reading the trail is not an audited event).
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> HttpResponse:
        from apps.core.services import audit_read_service
        from common.exceptions import UnauthorizedOrgAccess, ValidationError

        require_permission(request, "can_manage_org")

        # P137/H-02 (the second leg): the exports step-up gate — the
        # audit's named export surface (the org's whole trail walks out
        # as CSV): an MFA-enabled actor needs the fresh re-verification
        # window (the GitHub-sudo pattern) before the stream is built.
        # The non-MFA actor is untouched — the opt-in contract.
        from apps.core.services import mfa_service

        # P149/Leg B: the step-up window is session-lineage-bound
        caller = request.user
        if not isinstance(caller, AppUser) or caller.id is None:
            raise UnauthorizedOrgAccess("Authentication required.")
        mfa_service.require_step_up(
            caller.id, scope="exports", sid=mfa_service.actor_sid(request)
        )

        rows, total = audit_read_service.list_events(
            org_id,
            action=request.query_params.get("action") or None,
            entity_table=request.query_params.get("entity_table") or None,
        )
        if total > AUDIT_EXPORT_MAX_ROWS:
            raise ValidationError(
                "The filtered audit trail exceeds the export bound — narrow the "
                "filters or page the read surface",
                code="export_too_large",
                details={"total": total, "max": AUDIT_EXPORT_MAX_ROWS},
            )

        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(_EXPORT_FIELDS)
        for row in rows:
            writer.writerow([_csv_value(row, field) for field in _EXPORT_FIELDS])
        written = buffer.getvalue()
        # the canonical body for the digest: the header + data rows,
        # newline-JOINED (no trailing newline — the convention the
        # verifier recomputes; the csv writer's final terminator is
        # dropped, exactly one by construction: field-embedded
        # newlines are quoted, never terminators)
        body = written[:-1] if written.endswith("\n") else written
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()

        response = HttpResponse(
            f"{body}\n# rows: {total}\n# digest: {digest}\n",
            content_type="text/csv; charset=utf-8",
        )
        response["Content-Disposition"] = f'attachment; filename="ledgersg-audit-log-{org_id}.csv"'
        # P132/M-07 (audit 2): the companion disclosure — the export
        # response carries the host-level changed_fields cutoff as a
        # RESPONSE HEADER (the machine-readable companion a strict CSV
        # consumer reads with curl -D). The CSV body stays
        # byte-identical BY DESIGN (the P127 strict-consumer rationale
        # the list view's comment records): absent header = full
        # coverage, no NULL-delta window.
        cutoff = getattr(settings, "AUDIT_CHANGED_FIELDS_FROM", None)
        if cutoff:
            response["X-LedgerSG-Changed-Fields-From"] = str(cutoff)
        return response
