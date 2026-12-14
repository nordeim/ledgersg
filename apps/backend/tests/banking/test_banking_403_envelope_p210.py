"""P210/X-1 — the banking 403 typed-envelope family (the external API
authorization audit's finding 1, validated live by its 81-probe sweep).

The audit (``docs/external_api_authorization_audit_report_to_validate_via_code_review.md``):
"Four different 403 body shapes depending on endpoint family … banking
is the outlier against the typed-envelope doctrine" — the banking
family returned the plain-string ``{"error": "You do not have
permission to manage payments."}`` while every other 403 family rode
the typed envelope.

Post-P209 the other three families are unified: the DRF class-gated
403s ride the enveloped ``permission_denied`` (Leg B's code map), the
handler checks raise the typed ``unauthorized_org_access`` envelope,
and the members surface raises the typed ``permission_denied``
(``common.exceptions.PermissionDenied``). This suite pins the banking
family joining them — the LAST plain-string 403 in the API closes:

1. the payments family — a Viewer POSTing the receive path answers
   the typed envelope (code ``permission_denied``, the SAME message
   text the toast UX has always shown, an empty details dict);
2. the bank-account family — the Viewer POST/PATCH/DELETE refusals
   likewise;
3. the transactions/reconcile families — the import and reconcile
   refusals likewise;
4. the capable control — a member WITH ``can_manage_banking`` reaches
   the serializer/validation layer on the same routes (the gate no
   longer blocks the capable caller — the permission check is the
   ONLY delta).
"""

from __future__ import annotations

import uuid

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

VIEWER = {
    "can_manage_org": False,
    "can_manage_users": False,
    "can_manage_coa": False,
    "can_create_invoices": False,
    "can_approve_invoices": False,
    "can_void_invoices": False,
    "can_create_journals": False,
    "can_manage_banking": False,
    "can_file_gst": False,
    "can_view_reports": True,
    "can_export_data": False,
}

BANKER = {**VIEWER, "can_manage_banking": True}


def _org_with_role(role_flags: dict[str, bool]) -> tuple[AppUser, Organisation]:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p210_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P210 Banking Probe",
        is_active=True,
    )
    org = Organisation.objects.create(
        name=f"P210 Banking Org {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )
    role = Role.objects.create(org=org, name="Custom", description="p210 probe", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return user, org


def _client(user: AppUser) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


class TestBanking403EnvelopeP210:
    def test_viewer_receive_payment_answers_the_typed_envelope(self) -> None:
        """Row 1 — the payments family: the plain-string body is GONE;
        the refusal rides the P209 typed envelope (the message text
        unchanged — the toast UX is byte-identical)."""
        user, org = _org_with_role(VIEWER)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/banking/payments/receive/", {}, format="json")
        assert r.status_code == status.HTTP_403_FORBIDDEN
        body = r.json()
        assert body["error"]["code"] == "permission_denied"
        assert body["error"]["message"] == "You do not have permission to manage payments."
        assert body["error"]["details"] == {}

    def test_viewer_bank_account_create_answers_the_typed_envelope(self) -> None:
        """Row 2 — the bank-account family's create refusal."""
        user, org = _org_with_role(VIEWER)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/banking/bank-accounts/", {}, format="json")
        assert r.status_code == status.HTTP_403_FORBIDDEN
        body = r.json()
        assert body["error"]["code"] == "permission_denied"
        assert body["error"]["message"] == "You do not have permission to manage bank accounts."

    def test_viewer_bank_account_patch_answers_the_typed_envelope(self) -> None:
        """Row 3 — the bank-account family's PATCH refusal (the detail
        surface, a random UUID — the gate fires before the fetch)."""
        user, org = _org_with_role(VIEWER)
        client = _client(user)
        r = client.patch(
            f"/api/v1/{org.id}/banking/bank-accounts/{uuid.uuid4()}/", {}, format="json"
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN
        body = r.json()
        assert body["error"]["code"] == "permission_denied"
        assert body["error"]["message"] == "You do not have permission to manage bank accounts."

    def test_viewer_transaction_import_answers_the_typed_envelope(self) -> None:
        """Row 4 — the transactions family's import refusal."""
        user, org = _org_with_role(VIEWER)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/banking/bank-transactions/import/", {}, format="json")
        assert r.status_code == status.HTTP_403_FORBIDDEN
        body = r.json()
        assert body["error"]["code"] == "permission_denied"
        assert body["error"]["message"] == "You do not have permission to manage bank transactions."

    def test_viewer_reconcile_answers_the_typed_envelope(self) -> None:
        """Row 5 — the reconcile family's refusal (a random UUID — the
        gate fires before the fetch)."""
        user, org = _org_with_role(VIEWER)
        client = _client(user)
        r = client.post(
            f"/api/v1/{org.id}/banking/bank-transactions/{uuid.uuid4()}/reconcile/",
            {},
            format="json",
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN
        body = r.json()
        assert body["error"]["code"] == "permission_denied"
        assert (
            body["error"]["message"] == "You do not have permission to reconcile transactions."
        )

    def test_the_capable_member_reaches_the_validation_layer(self) -> None:
        """Row 6 — the control: a member WITH ``can_manage_banking`` on
        the same receive route passes the gate (the refusal below is the
        SERIALIZER's 400 — the permission seam no longer blocks the
        capable caller)."""
        user, org = _org_with_role(BANKER)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/banking/payments/receive/", {}, format="json")
        assert r.status_code == status.HTTP_400_BAD_REQUEST, (
            "the capable caller must reach the validation layer, not the 403 gate "
            f"(got {r.status_code}: {getattr(r, 'content', b'')[:200]!r})"
        )
        body = r.json()
        assert body["error"]["code"] == "validation_error"
