"""P88 — the tenant contextvar leak (Finding E, Verified live this session).

``TenantContextMiddleware.__call__`` sets ``_current_org_id`` for every
org-scoped request and NEVER resets it. The contextvar therefore leaks
past the request end on the executing context — and ``TenantModel.save``
auto-fills ``org_id`` from that contextvar whenever a tenant row is saved
with org unset. The composition is a cross-tenant data-corruption vector:
a tenant row created after ANY org-scoped request on the same execution
context inherits the PREVIOUS request's org.

The first observed failure (this session): the P88 roles-endpoint test
batch — a system role (``org=None``) created after an org-scoped API
call raised ``ForeignKeyViolation`` because ``save()`` auto-filled the
stale org id from the earlier test's request.

The contract pinned here: after the middleware returns, the contextvar
must hold its pre-request value (None) — and a tenant row saved with
org unset must NOT inherit a stale org id.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.contrib.auth import get_user_model
from django.http import HttpRequest, HttpResponse
from django.test import RequestFactory
from django.utils import timezone

from apps.core.models import Organisation, Role, UserOrganisation
from common.middleware.tenant_context import (
    TenantContextMiddleware,
    get_current_org_id,
)

if TYPE_CHECKING:
    from apps.core.models import AppUser

User = get_user_model()

pytestmark = pytest.mark.django_db


@pytest.fixture
def leak_org() -> Organisation:
    org = Organisation.objects.create(
        name="P88 Contextvar Leak Org",
        base_currency="SGD",
        gst_registered=False,
    )
    return org


@pytest.fixture
def leak_user(leak_org: Organisation) -> AppUser:
    role = Role.objects.create(org=leak_org, name="Owner", can_manage_users=True)
    user = User.objects.create_user(email="p88-leak@example.com", password="testpass123")
    UserOrganisation.objects.create(user=user, org=leak_org, role=role, accepted_at=timezone.now())
    return user


def _org_scoped_request(org: Organisation) -> HttpRequest:
    factory = RequestFactory()
    request = factory.get(f"/api/v1/{org.id}/roles/")
    # the middleware authenticates via request.user here
    return request


def _run_middleware(request: HttpRequest, user: AppUser) -> HttpResponse:
    request.user = user
    mw = TenantContextMiddleware(lambda r: HttpResponse("ok"))
    return mw(request)


class TestContextvarLeak:
    def test_contextvar_is_none_before_request(self, leak_user: AppUser) -> None:
        assert get_current_org_id() is None

    def test_contextvar_reset_after_org_scoped_request(
        self, leak_org: Organisation, leak_user: AppUser
    ) -> None:
        """THE contract: the middleware restores the pre-request value
        once the response returns — no cross-request leakage on the
        executing context."""
        request = _org_scoped_request(leak_org)
        response = _run_middleware(request, leak_user)
        assert response.status_code == 200
        assert get_current_org_id() is None, (
            f"current_org_id leaked past the request: {get_current_org_id()}"
        )

    def test_tenant_row_saved_after_request_keeps_org_unset(
        self, leak_org: Organisation, leak_user: AppUser
    ) -> None:
        """The observable consequence: a Role created with org=None
        AFTER an org-scoped request must stay a system role — the
        auto-fill must not see the stale org id."""
        request = _org_scoped_request(leak_org)
        response = _run_middleware(request, leak_user)
        assert response.status_code == 200

        system_role = Role.objects.create(name="P88 Post-Request System")
        system_role.refresh_from_db()
        assert system_role.org_id is None, (
            f"the tenant auto-fill inherited the stale org: {system_role.org_id}"
        )
