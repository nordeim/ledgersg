"""
AuditEventLog model for LedgerSG.

Maps to audit.event_log table.
"""

import logging
import typing
import uuid

from django.contrib.postgres.fields import ArrayField
from django.db import connection, models, transaction

logger = logging.getLogger(__name__)


class AuditEventLog(models.Model):
    """Immutable audit trail for IRAS compliance."""

    ACTION_CHOICES = [
        ("CREATE", "Create"),
        ("UPDATE", "Update"),
        ("DELETE", "Delete"),
        ("APPROVE", "Approve"),
        ("VOID", "Void"),
        ("REVERSE", "Reverse"),
        ("FILE", "File"),
        ("SEND", "Send"),
        ("RECONCILE", "Reconcile"),
        ("LOGIN", "Login"),
        ("LOGOUT", "Logout"),
        ("EXPORT", "Export"),
        ("IMPORT", "Import"),
        ("SETTINGS_CHANGE", "Settings Change"),
    ]

    id = models.BigAutoField(primary_key=True, db_column="id")
    # P11/M-8: nullable — LOGIN/LOGOUT rows for users with no organisation
    # yet (pre-org logins) have no org context.
    # P81 (audit report 1's H-02): on_delete=DO_NOTHING — the DB table
    # (schema §audit.event_log) carries NO foreign key by design (the
    # immutability doctrine: the trail survives the org); the pre-P81
    # ORM-level CASCADE declared a deletion path the DDL never
    # sanctioned (a Django collector would plan audit-row deletions
    # the documented design forbids).
    org = models.ForeignKey(
        "Organisation",
        null=True,
        blank=True,
        on_delete=models.DO_NOTHING,
        db_column="org_id",
    )
    user = models.ForeignKey(
        "AppUser", null=True, blank=True, on_delete=models.SET_NULL, db_column="user_id"
    )
    session_id = models.CharField(max_length=64, blank=True, db_column="session_id")

    action = models.CharField(max_length=30, db_column="action", choices=ACTION_CHOICES)
    entity_schema = models.CharField(max_length=30, db_column="entity_schema")
    entity_table = models.CharField(max_length=50, db_column="entity_table")
    entity_id = models.UUIDField(db_column="entity_id")

    old_data = models.JSONField(null=True, db_column="old_data")
    new_data = models.JSONField(null=True, db_column="new_data")
    changed_fields = ArrayField(
        models.CharField(max_length=100), default=list, blank=True, db_column="changed_fields"
    )

    ip_address = models.GenericIPAddressField(null=True, db_column="ip_address")
    user_agent = models.TextField(blank=True, db_column="user_agent")
    request_path = models.CharField(max_length=500, blank=True, db_column="request_path")

    created_at = models.DateTimeField(auto_now_add=True, db_column="created_at")

    # P65/BE-M1: the SECURITY DEFINER writer. Direct INSERT into
    # audit.event_log is policy-denied for the runtime role (schema §19,
    # v1.2.4): the only write path is audit.append_event, which DERIVES the
    # org from a live whitelisted subject row — the audited entity itself
    # (or its org_source anchor for the import-batch / post-delete shapes),
    # the acting user's default membership for the LOGIN/LOGOUT auth
    # shape. This helper is the typed call every emission site uses; the
    # org is never a free parameter and no tenant-context dance is needed.
    @classmethod
    def emit(
        cls,
        *,
        user_id: uuid.UUID | None,
        action: str,
        entity_schema: str,
        entity_table: str,
        entity_id: uuid.UUID | None,
        org_source_schema: str | None = None,
        org_source_table: str | None = None,
        org_source_id: uuid.UUID | None = None,
        old_data: dict[str, typing.Any] | None = None,
        new_data: dict[str, typing.Any] | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        request_path: str | None = None,
        critical: bool = False,
    ) -> int | None:
        """Append one audit row through the SECURITY DEFINER writer.

        The org is derived inside audit.append_event — from the audited
        entity row itself, or (only for the import-batch and post-delete
        shapes) from the explicit org_source anchor: a LIVE whitelisted
        row (the import's bank_account, the unallocate's locked payment)
        whose own org is the ground truth.

        Returns the landed row's id (or None — never raises into the
        caller's flow: emission failures are logged, matching the
        _emit_auth_audit contract the sites already honor).

        P126 (audit 1's M-03, the fail-open leg): pass ``critical=True``
        for SECURITY-RELEVENT emissions (the audit's "role changes" —
        the membership mutations). A critical emission that cannot land
        is logged at ERROR and RE-RAISED: the caller's transaction rolls
        back, so the privileged mutation and its audit row are ATOMIC —
        a role change that cannot be audited does not happen. The
        default stays fail-open (an observability row must never break
        the operation it observes).
        """
        import json

        from common.audit_metrics import increment as _increment

        params = [
            str(user_id) if user_id is not None else None,
            action,
            entity_schema,
            entity_table,
            str(entity_id) if entity_id is not None else None,
            org_source_schema,
            org_source_table,
            str(org_source_id) if org_source_id is not None else None,
            json.dumps(old_data) if old_data is not None else None,
            json.dumps(new_data) if new_data is not None else None,
            str(ip_address) if ip_address is not None else None,
            user_agent,
            request_path,
        ]
        try:
            # P223 (report 5's LSG8-M06 — the transaction-poisoning
            # class): the emission runs inside its own savepoint on the
            # NON-critical branch. Under ATOMIC_REQUESTS the caller's
            # transaction is already open; a DB error inside the
            # writer (a CHECK violation on an unknown/merged action
            # word, a whitelist RAISE) puts the OUTER transaction in
            # the aborted state, and the Python ``except`` cannot
            # un-abort it — the next statement in the request dies
            # "current transaction is aborted" (the exact mechanism
            # behind the P221 fused-literal regression's 36-suite
            # failures). ``transaction.atomic()`` here opens a
            # savepoint: a failed emission rolls back ONLY itself,
            # and the caller's transaction stays usable. The
            # CRITICAL branch (``critical=True``) deliberately does
            # NOT take the savepoint: the P126 doctrine wants its
            # failure to roll the caller back WITH it (the privileged
            # mutation and its audit row stay atomic).
            if critical:
                with connection.cursor() as cursor:
                    # every parameter is cast explicitly: psycopg sends the
                    # un-cast text params as `unknown`, which fails Postgres'
                    # function-signature resolution (proven live — the
                    # emission silently died behind the except below).
                    cursor.execute(
                        "SELECT audit.append_event("
                        "%s::uuid, %s::text, %s::text, %s::text, %s::uuid, "
                        "%s::text, %s::text, %s::uuid, "
                        "%s::jsonb, %s::jsonb, %s::inet, %s::text, %s::text)",
                        params,
                    )
                    row = cursor.fetchone()
                    # P134 (audit 2's M-02 rider): the success leg of the
                    # metrics seam — the landed row counts toward total.
                    _increment("emit_total")
                    return row[0] if row else None
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute(
                    "SELECT audit.append_event("
                    "%s::uuid, %s::text, %s::text, %s::text, %s::uuid, "
                    "%s::text, %s::text, %s::uuid, "
                    "%s::jsonb, %s::jsonb, %s::inet, %s::text, %s::text)",
                    params,
                )
                row = cursor.fetchone()
                # P134 (audit 2's M-02 rider): the success leg of the
                # metrics seam — the landed row counts toward total.
                _increment("emit_total")
                return row[0] if row else None
        except Exception:  # noqa: BLE001 — the fail-open default: audit emission must never break the caller's transaction (the row is observability, not the operation); the warning carries the failure
            # P126 (audit 1's M-03): a CRITICAL emission re-raises — the
            # security-relevant mutation and its audit row are atomic.
            log = logger.error if critical else logger.warning
            log(
                "audit emission failed (%s) for %s on %s.%s %s",
                "CRITICAL — the caller's transaction rolls back"
                if critical
                else "fail-open — the row is observability",
                action,
                entity_schema,
                entity_table,
                entity_id,
                exc_info=True,
            )
            # P134 (audit 2's M-02 rider): the failure legs of the
            # metrics seam — the silent fail-open drop becomes an
            # operations-visible number on the health surface (the
            # observability-outage trap is honored: process-local
            # counters, never a DB-backed metric — a DB-backed counter
            # dies with the writer outage it measures).
            _increment("emit_total")
            _increment("emit_failed")
            if critical:
                _increment("emit_failed_critical")
            if critical:
                raise
            return None

    class Meta:
        managed = False
        db_table = 'audit"."event_log'
