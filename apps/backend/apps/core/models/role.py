"""
Role model for LedgerSG.

Defines permission roles within an organisation.
Maps to core.role table.
"""

from django.db import models

from common.models import TenantModel


class Role(TenantModel):
    """
    Role model for RBAC (Role-Based Access Control).

    Maps to core.role table.
    Each role has granular permission flags.
    """

    # Role name
    name = models.CharField(
        max_length=100,
        db_column="name",
    )
    description = models.TextField(
        blank=True,
        db_column="description",
    )

    # Permission flags
    can_manage_org = models.BooleanField(
        default=False,
        db_column="can_manage_org",
        help_text="Can modify organisation settings",
    )
    can_manage_users = models.BooleanField(
        default=False,
        db_column="can_manage_users",
        help_text="Can invite and manage users",
    )
    can_manage_coa = models.BooleanField(
        default=False,
        db_column="can_manage_coa",
        help_text="Can modify Chart of Accounts",
    )
    can_create_invoices = models.BooleanField(
        default=True,
        db_column="can_create_invoices",
        help_text="Can create and edit draft invoices",
    )
    can_approve_invoices = models.BooleanField(
        default=False,
        db_column="can_approve_invoices",
        help_text="Can approve invoices (creates journal entries)",
    )
    can_void_invoices = models.BooleanField(
        default=False,
        db_column="can_void_invoices",
        help_text="Can void approved invoices",
    )
    can_create_journals = models.BooleanField(
        default=False,
        db_column="can_create_journals",
        help_text="Can create manual journal entries",
    )
    can_manage_banking = models.BooleanField(
        default=False,
        db_column="can_manage_banking",
        help_text="Can manage bank accounts and reconciliation",
    )
    can_file_gst = models.BooleanField(
        default=False,
        db_column="can_file_gst",
        help_text="Can file GST returns",
    )
    can_view_reports = models.BooleanField(
        default=True,
        db_column="can_view_reports",
        help_text="Can view financial reports",
    )
    can_export_data = models.BooleanField(
        default=False,
        db_column="can_export_data",
        help_text="Can export data (CSV, Excel, PDF)",
    )
    # P102/M-03: the PDPA masking flag — FALSE masks contact
    # email/phone/fax on every read (the read-only Viewer system seed).
    can_view_contact_pii = models.BooleanField(
        default=True,
        db_column="can_view_contact_pii",
        help_text="Sees unmasked contact email/phone/fax (PDPA masking)",
    )

    # System roles cannot be deleted or modified
    is_system = models.BooleanField(
        default=False,
        db_column="is_system",
    )

    # Soft delete
    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="deleted_at",
    )

    class Meta:
        managed = False
        db_table = 'core"."role'
        verbose_name = "role"
        verbose_name_plural = "roles"
        unique_together = [["org", "name"]]

    # P139/H-02 (v1.2.33): the privileged-class flag set — the seven
    # CONTROL flags (manage-org / manage-users / approve / void / file /
    # banking / export). The creation tier (create-invoices /
    # create-journals / view-reports / view-pii) is deliberately NOT
    # privileged: the audit's own wording names "approvers/admins" —
    # the roles whose phished password yields filing/payment/export
    # CONTROL, not merely data entry.
    PRIVILEGED_FLAGS = (
        "can_manage_org",
        "can_manage_users",
        "can_approve_invoices",
        "can_void_invoices",
        "can_file_gst",
        "can_manage_banking",
        "can_export_data",
    )

    @property
    def is_privileged(self) -> bool:
        """Whether this role is in the privileged class (the
        mandatory-second-factor doctrine at the escalation seam —
        membership_service.change_member_role gates on it)."""
        return any(getattr(self, flag) for flag in self.PRIVILEGED_FLAGS)

    def __str__(self) -> str:
        return f"{self.name} ({self.org.name})"
