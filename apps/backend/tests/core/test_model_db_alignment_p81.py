"""P81/AUDIT — the model/DB alignment suite (audit report 1's H-02 + M-01).

Two model/DB drifts, both verified in source this session (the audit
reports' findings; the DB side checked directly):

- H-02: ``AuditEventLog.org`` declares ``on_delete=CASCADE`` — but the
  DB table (database_schema.sql §audit.event_log, verified: NO
  REFERENCES clause) carries NO foreign key by design (the documented
  immutability doctrine: the trail survives the org). The ORM-level
  CASCADE is a deletion hazard the DDL never sanctioned: a Django
  collector (admin delete, cascade helper) would plan audit-row
  deletions the documented design forbids. The alignment:
  ``on_delete=DO_NOTHING`` — the model now expresses the no-FK truth
  (an org deletion with surviving audit rows is the DB's own
  RESTRICT-less reality; the collector is refused by the missing FK
  anyway — DO_NOTHING makes the model stop LYING about intent).

- M-01: ``Contact.contact_type`` is a blank-allowed CharField with no
  default, but the DB's ``contact_contact_type_check`` forbids blank
  (P80 hit it live: the backfill's first draft raised IntegrityError).
  The alignment: ``default="CUSTOMER"`` — a model-level save without
  an explicit type now produces a row the DB accepts (the API layer
  already requires/sets it; this is the last unguarded path).
"""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.django_db


class TestAuditModelAlignment:
    """T4a: the audit model expresses the no-FK design."""

    def test_audit_event_log_org_on_delete_is_do_nothing(self) -> None:
        """The documented design: the audit table carries no FK and the
        trail is immutable — the model must not declare a cascade the
        DDL never sanctioned (audit H-02)."""
        from apps.core.models.audit_event_log import AuditEventLog

        field = AuditEventLog._meta.get_field("org")
        assert field.remote_field.on_delete.__name__ == "DO_NOTHING", (
            "AuditEventLog.org must be on_delete=DO_NOTHING — the DB "
            "table carries no FK by design (the immutability doctrine); "
            "CASCADE plans audit-row deletions the design forbids"
        )

    def test_audit_event_log_is_unmanaged(self) -> None:
        """The SQL-First doctrine: the model never owns the DDL."""
        from apps.core.models.audit_event_log import AuditEventLog

        assert AuditEventLog._meta.managed is False


class TestContactTypeAlignment:
    """T4b: the contact model accepts what the DB CHECK demands."""

    def test_contact_type_has_db_check_compatible_default(self, test_organisation) -> None:
        """A contact saved WITHOUT an explicit contact_type must land a
        row the DB's contact_contact_type_check accepts (P80's live
        IntegrityError, closed at the model layer)."""
        from apps.core.models import Contact

        contact = Contact(org=test_organisation, name="P81-NO-TYPE")
        contact.save()

        contact.refresh_from_db()
        assert contact.contact_type == "CUSTOMER", (
            "the model default must be a value the DB CHECK accepts "
            "(blank is forbidden at the DB; the model must not emit it)"
        )

    def test_contact_type_default_is_declared(self) -> None:
        """The field declaration itself carries the default (not just
        the serializer path)."""
        from apps.core.models import Contact

        field = Contact._meta.get_field("contact_type")
        assert field.default == "CUSTOMER"
