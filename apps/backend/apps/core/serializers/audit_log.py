"""P105/B — the audit-event read serializer (the first reader's row shape).

The trail's substance for the governance console: the action, the
entity triple, the actor's email, the changed-fields list, the
request context (ip / user_agent / request_path), the timestamp,
and the old/new data blobs (the evidence itself — the read is the
org-governance surface over the org's own rows, manager-gated in the
view).
"""

from __future__ import annotations

from rest_framework import serializers

from apps.core.models import AuditEventLog


class AuditEventSerializer(serializers.ModelSerializer[AuditEventLog]):
    """The read row for ``GET /orgs/{org}/audit-log/``."""

    actor_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = AuditEventLog
        fields = [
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
        read_only_fields = fields
