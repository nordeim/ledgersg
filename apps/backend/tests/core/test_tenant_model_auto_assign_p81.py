"""P81/CORE — the TenantModel auto-assign regression suite.

The P81 context (audit report 1's H-01, CONFIRMED-LIVE this session —
executed before the fix): ``TenantModel.save()`` guarded its
auto-assign path with ``if not self.org:`` — but with ``org_id``
unset, the ``org`` descriptor RAISES ``RelatedObjectDoesNotExist``
(a ``DoesNotExist`` subclass, not falsy), so the middleware-context
auto-assignment the method was written for could never run: any
``TenantModel`` subclass saved without an explicit org raised instead
of populating ``org_id`` from the tenant context. (Every service path
passes ``org`` explicitly, which is why the suite stayed green.)

The executed RED (pre-fix):

    c = Contact(name='H01-PROBE', contact_type='CUSTOMER', is_customer=True)
    c.save()   # with a current-org context in place
    → RelatedObjectDoesNotExist: Contact has no org.

The fix: guard on the raw column (``if not self.org_id:``) — the
audit's own recommended shape. The context the fix reads is the
middleware's contextvar (``_current_org_id``), the application-layer
mirror of the RLS GUC — set by ``TenantContextMiddleware`` per request
(the same variable ``get_current_org_id()`` returns).
"""

from __future__ import annotations

import pytest

from apps.core.models import Contact

pytestmark = pytest.mark.django_db


class TestTenantModelAutoAssign:
    """T3: the middleware-context auto-assignment actually runs."""

    def test_save_without_org_populates_from_context(
        self, test_organisation
    ):
        """A TenantModel saved with NO org and a current-org context in
        place must populate org_id from the context — the documented
        contract of TenantModel.save(). Pre-P81 this raised
        RelatedObjectDoesNotExist (executed RED)."""
        from common.middleware.tenant_context import _current_org_id

        token = _current_org_id.set(test_organisation.id)
        try:
            contact = Contact(
                name="P81-TENANT-AUTO-ASSIGN",
                contact_type="CUSTOMER",
                is_customer=True,
            )
            contact.save()  # pre-P81: RelatedObjectDoesNotExist
        finally:
            _current_org_id.reset(token)

        assert contact.org_id == test_organisation.id, (
            "TenantModel.save() must auto-assign org_id from the tenant "
            "context when no org was passed (audit H-01)"
        )

    def test_save_with_explicit_org_is_untouched(self, test_organisation):
        """The explicit-org path is unchanged: the context must never
        OVERRIDE an org the caller passed."""
        from apps.core.models import Organisation
        from common.middleware.tenant_context import _current_org_id

        other = Organisation.objects.create(name="P81-Other-Org")
        token = _current_org_id.set(other.id)
        try:
            contact = Contact(
                org=test_organisation,
                name="P81-EXPLICIT-ORG",
                contact_type="CUSTOMER",
                is_customer=True,
            )
            contact.save()
        finally:
            _current_org_id.reset(token)

        assert contact.org_id == test_organisation.id, (
            "an explicit org must survive the save (the context only "
            "fills the EMPTY case)"
        )
