"""
Abstract base models for LedgerSG.

All models inherit from these base classes to ensure consistency
in primary keys, timestamps, and multi-tenancy.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable

    from django.db.models.base import ModelBase

from django.db import models


class BaseModel(models.Model):
    """
    Abstract base model with UUID primary key and timestamps.

    All models in the system inherit from this class.
    Uses unmanaged models since schema is DDL-managed.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        db_column="id",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_column="created_at",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        db_column="updated_at",
    )

    class Meta:
        abstract = True
        managed = False  # Schema is DDL-managed

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id})>"

    def __str__(self) -> str:
        return f"{self.__class__.__name__}({self.id})"


class TenantModel(BaseModel):
    """
    Abstract model for all multi-tenant tables.

    Adds org_id foreign key to core.organisation.
    All tenant-scoped models inherit from this class.

    The org_id is set automatically from the request context via middleware.
    All queries are further filtered by PostgreSQL RLS policies.
    """

    org = models.ForeignKey(
        "core.Organisation",
        on_delete=models.CASCADE,
        db_column="org_id",
        editable=False,
        related_name="%(class)s_set",
    )

    class Meta:
        abstract = True
        managed = False

    def save(self, **kwargs: Any) -> None:
        """
        Override save to automatically set org_id from context if not set.

        P81 (audit report 1's H-01, confirmed-live): the guard reads the
        RAW column (``self.org_id``), not the ``org`` descriptor — with
        org_id unset, ``self.org`` raises ``RelatedObjectDoesNotExist``
        (a ``DoesNotExist`` subclass, not falsy), so the auto-assignment
        this method exists for could never run: any TenantModel saved
        without an explicit org raised instead of populating from the
        tenant context.
        """
        if not self.org_id:
            from common.middleware.tenant_context import get_current_org_id

            org_id = get_current_org_id()
            if org_id:
                self.org_id = org_id
        super().save(**kwargs)


class ImmutableModel(BaseModel):
    """
    Abstract model for immutable records.

    Overrides save() to block updates after initial creation.
    Used for journal entries and audit logs.
    """

    class Meta:
        abstract = True
        managed = False

    def save(
        self,
        *,
        force_insert: bool | tuple[ModelBase, ...] = False,
        force_update: bool = False,
        using: str | None = None,
        update_fields: Iterable[str] | None = None,
    ) -> None:
        """
        Prevent updates to immutable records.
        """
        if self.pk and not force_insert:
            raise ImmutabilityError(
                f"{self.__class__.__name__} is immutable and cannot be updated."
            )
        super().save(force_insert=True, using=using, update_fields=update_fields)


# P13/B-5: the typed 409 variant from common.exceptions (a LedgerSGException
# mapping to the ``immutable_record`` envelope). The pre-P13 plain-Exception
# variant fell through the DRF handler as a 500, breaking the typed-exception
# contract; nothing imported it, so it is replaced outright.
from common.exceptions import ImmutabilityError  # noqa: E402
