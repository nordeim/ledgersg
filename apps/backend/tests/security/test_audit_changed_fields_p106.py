"""P106 — the audit-trail diff completion (audit 2's H-05).

The 2026-12-06 independent audit (report 2, H-05) and the P105 session
both observed trigger-written audit rows carrying ``changed_fields``
NULL — the P105 fix rendered defensively and pinned the UI; the DATA
gap stayed. This session traced the root cause precisely:

* the SQL trigger ``audit.log_change`` DOES compute the diff (the
  ``v_changed`` loop over ``jsonb_object_keys``);
* the SECURITY DEFINER writer ``audit.append_event`` — the path every
  service-level emission (breach assessments, consent lifecycle, data
  erasures, ...) rides — INSERTs without a ``changed_fields`` column at
  all, and the column carries NO default → NULL, forever.

The fix (schema v1.2.14): ``append_event`` computes the diff from
``p_old_data``/``p_new_data`` (the trigger's own semantics — keys whose
values differ; single-sided payloads land ``'{}'``), and the column
gains ``DEFAULT '{}' NOT NULL`` so the NULL class is structurally
impossible. This module pins both halves.
"""

import pytest
from django.db import connection

from apps.core.models import AuditEventLog
from tests.conftest import create_test_contact

pytestmark = pytest.mark.django_db


def _column_shape() -> dict:
    """The live column contract straight from the catalog."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT is_nullable, column_default
            FROM information_schema.columns
            WHERE table_schema = 'audit' AND table_name = 'event_log'
              AND column_name = 'changed_fields'
            """
        )
        row = cursor.fetchone()
    return {"is_nullable": row[0], "default": row[1]}


class TestColumnContract:
    def test_changed_fields_is_not_null_with_the_empty_default(self) -> None:
        shape = _column_shape()
        assert shape["is_nullable"] == "NO", (
            "the NULL class must be structurally impossible — the P105 "
            "defensive render stays as defence-in-depth, not the contract"
        )
        assert shape["default"] is not None and "'{}'" in shape["default"], (
            f"a fresh row without a diff must land '{{}}' (got default {shape['default']!r})"
        )


class TestEmissionDiff:
    """The append_event path lands the diff (the NULL-class root cause)."""

    def test_update_shaped_emission_lands_the_diff(self, test_organisation) -> None:
        contact = create_test_contact(test_organisation)

        row_id = AuditEventLog.emit(
            user_id=None,
            action="SETTINGS_CHANGE",
            entity_schema="invoicing",
            entity_table="contact",
            entity_id=contact.id,
            old_data={"notes": "old", "name": contact.name},
            new_data={"notes": "new", "name": contact.name},
        )
        assert row_id, "the emission must land"

        row = AuditEventLog.objects.get(id=row_id)
        assert sorted(row.changed_fields or []) == ["notes"], (
            f"the writer must compute the changed-field diff (got {row.changed_fields!r})"
        )

    def test_single_sided_emission_lands_the_empty_list(self, test_organisation) -> None:
        contact = create_test_contact(test_organisation)

        row_id = AuditEventLog.emit(
            user_id=None,
            action="CONSENT_GRANT",
            entity_schema="invoicing",
            entity_table="contact",
            entity_id=contact.id,
            new_data={"purpose": "MARKETING", "channel": "EMAIL"},
        )
        assert row_id

        row = AuditEventLog.objects.get(id=row_id)
        assert row.changed_fields == [], (
            "a CREATE-shaped emission lands the empty list, never NULL "
            f"(got {row.changed_fields!r})"
        )

    def test_no_payload_emission_lands_the_empty_list(self, test_organisation) -> None:
        contact = create_test_contact(test_organisation)

        row_id = AuditEventLog.emit(
            user_id=None,
            action="DATA_EXPORT",
            entity_schema="invoicing",
            entity_table="contact",
            entity_id=contact.id,
        )
        assert row_id

        row = AuditEventLog.objects.get(id=row_id)
        assert row.changed_fields == []


class TestTriggerPathUnchanged:
    """The trigger already computed the diff — it must keep doing so."""

    def test_an_update_through_the_trigger_lands_its_diff(self, test_organisation) -> None:
        contact = create_test_contact(test_organisation, name="Before Name")
        AuditEventLog.objects.filter(
            entity_table="contact", entity_id=contact.id
        ).delete()  # drop the CREATE row so the UPDATE row is unambiguous

        contact.name = "After Name"
        contact.save()

        row = (
            AuditEventLog.objects.filter(
                entity_table="contact", entity_id=contact.id, action="UPDATE"
            )
            .order_by("-id")
            .first()
        )
        assert row is not None, "the trigger must fire on the ORM update"
        assert "name" in (row.changed_fields or []), (
            f"the trigger's own diff must survive (got {row.changed_fields!r})"
        )
