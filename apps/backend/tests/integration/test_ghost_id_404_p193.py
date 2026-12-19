"""
P193 (report 1's M-1) — well-formed ghost IDs on WRITE endpoints must
answer the typed 404 envelope, never a 500.

The 2026-12-12 audit's live evidence: `POST …/documents/{ghost}/approve/`,
`…/void/`, `POST …/gst/returns/{ghost}/` (generate), `POST …/gst/returns/
{ghost}/file/` all answered HTTP 500 for random UUIDs while the same IDs on
GET endpoints answered 404. Root cause: `custom_exception_handler` maps
`LedgerSGException` + `Ratelimited` and then falls back to DRF's default —
which does NOT map Django's `ObjectDoesNotExist`; the ≥29 unguarded
`select_for_update().get(...)` sites across the services raise the Django
shape and escape as 500s.

The fix is the single-source change (the audit's own words): the central
handler gains the `ObjectDoesNotExist` → 404 `not_found` mapping and every
service site inherits it. This module pins the contract per endpoint
family: a random (well-formed, routable) UUID on the write path answers
404 with the `{"error": {"code": "not_found", …}}` envelope — the same
envelope the guarded services already produce via `ResourceNotFound`.

The isolation doctrine: each row walks ONE endpoint with its minimal
valid-shaped body (the 404 must fire on the LOOKUP, before any body
validation could refuse differently) — the M-1 contract is the status +
envelope, never the body's business refusal.
"""

import uuid

import pytest
from django.utils import timezone
from rest_framework import status

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db


def _org_with_member():
    """The sweep org: an Owner member carrying the WRITE capability
    flags (the HasOrgPermission doctrine: `org_role` is the
    middleware-set role-flag mapping, and the write views' permission
    classes read the specific booleans — a name-only role would 403
    before the ghost lookup ever ran, which is not this module's
    contract)."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"ghost_{uuid.uuid4().hex[:8]}@example.com",
        full_name="Ghost Sweep Tester",
        is_active=True,
    )
    org = Organisation.objects.create(
        name="Ghost Sweep Org",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T{uuid.uuid4().hex[:9].upper()}",
    )
    role = Role.objects.create(
        org=org,
        name="Owner",
        description="o",
        can_approve_invoices=True,
        can_void_invoices=True,
        can_create_journals=True,
        can_manage_banking=True,
        can_file_gst=True,
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return user, org


def _client(user):
    from rest_framework.test import APIClient
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


# The audit's named write families: (label, route template, method, body).
# Well-formed random UUIDs — the routing layer accepts them, the service
# lookup is what must refuse. Bodies are the minimal valid shapes so the
# refusal fires at the lookup (or the endpoint's own designed
# field-level guard), never at shape validation.
GHOST_WRITE_SWEEP = [
    (
        "document-approve",
        "invoicing/documents/{ghost}/approve/",
        "post",
        {},
    ),
    (
        "document-void",
        "invoicing/documents/{ghost}/void/",
        "post",
        {"reason": "sweep"},
    ),
    (
        "gst-return-generate",
        "gst/returns/{ghost}/",
        "post",
        {},
    ),
    (
        "gst-return-file",
        "gst/returns/{ghost}/file/",
        "post",
        {"filing_reference": "SWEEP-REF-1"},
    ),
    (
        "gst-return-review",
        "gst/returns/{ghost}/review/",
        "post",
        {},
    ),
    (
        "payment-allocate",
        "banking/payments/{ghost}/allocate/",
        "post",
        # the serializer's own payment_id guard queries the DB and
        # answers the typed 400 "Payment not found in this organisation."
        # — the endpoint's DESIGNED refusal; the row pins never-5xx + the
        # refusal naming the miss (404-through-the-handler never runs:
        # field validation fires first)
        {"payment_id": "{ghost}", "allocations": []},
    ),
    (
        "payment-void",
        "banking/payments/{ghost}/void/",
        "post",
        {"reason": "sweep"},
    ),
    (
        "bank-account-patch",
        "banking/bank-accounts/{ghost}/",
        "patch",
        {"account_name": "Sweep"},
    ),
    (
        "bank-tx-reconcile",
        "banking/bank-transactions/{ghost}/reconcile/",
        "post",
        {"payment_id": "{ghost}"},
    ),
    (
        "journal-entry-reverse",
        "journal-entries/entries/{ghost}/reverse/",
        "post",
        {"reason": "sweep", "reversal_date": "2026-12-12"},
    ),
]


class TestGhostIdWriteEndpoints404:
    @pytest.mark.parametrize(
        "label, route_template, method, body",
        GHOST_WRITE_SWEEP,
        ids=[row[0] for row in GHOST_WRITE_SWEEP],
    )
    def test_ghost_id_answers_typed_404_not_500(
        self, label, route_template, method, body
    ):
        """RED for M-1: a random UUID on a write endpoint must answer
        the typed 404 envelope — today the unguarded `.get()` sites
        raise `ObjectDoesNotExist` and the handler's DRF fallback
        renders the 500. The serializer-guarded pair (payment-allocate,
        bank-tx-reconcile) answers its OWN designed typed refusal at
        field validation — the row pins the same never-5xx contract
        (a typed 4xx naming the miss, never the bare DRF 500)."""
        user, org = _org_with_member()
        client = _client(user)
        ghost = str(uuid.uuid4())

        url = f"/api/v1/{org.id}/{route_template.format(ghost=ghost)}"
        payload = {
            key: value.format(ghost=ghost) if isinstance(value, str) else value
            for key, value in body.items()
        }
        response = getattr(client, method)(url, payload, format="json")

        data = getattr(response, "data", None)
        assert response.status_code != status.HTTP_500_INTERNAL_SERVER_ERROR, (
            f"[{label}] a well-formed ghost id on a WRITE endpoint must "
            f"never answer 500 — got {response.status_code} "
            f"({getattr(response, 'data', None)})"
        )
        if response.status_code == status.HTTP_400_BAD_REQUEST:
            # The DESIGNED field-level guards (payment-allocate's and
            # bank-tx-reconcile's own payment_id validation) answer a
            # typed 400 naming the miss — the M-1 contract's
            # never-5xx/typed-refusal half; the row pins their message.
            assert "not found" in str(data).lower(), (
                f"[{label}] a 400 on a ghost write must be the designed "
                f"field guard naming the miss — got {data}"
            )
            return
        assert response.status_code == status.HTTP_404_NOT_FOUND, (
            f"[{label}] a well-formed ghost id on a WRITE endpoint must "
            f"answer 404 — got {response.status_code} "
            f"({getattr(response, 'data', None)})"
        )
        if isinstance(data, dict) and "error" in data:
            assert data["error"].get("code") == "not_found", (
                f"[{label}] the 404 must carry the typed not_found "
                f"envelope — got {data}"
            )

    def test_ghost_id_get_still_404(self) -> None:
        """The GET side's standing contract (P11's doctrine) — unchanged
        by the handler mapping; the row pins that the fix never narrows
        the GET path."""
        user, org = _org_with_member()
        client = _client(user)
        ghost = str(uuid.uuid4())

        response = client.get(
            f"/api/v1/{org.id}/invoicing/documents/{ghost}/", format="json"
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_handler_maps_objectdoesnotexist_directly(self) -> None:
        """The single-source pin: the handler converts a bare
        `ObjectDoesNotExist` into the typed 404 envelope (the mapping
        the 29+ service sites inherit — the audit's own fix doctrine)."""
        from django.core.exceptions import ObjectDoesNotExist

        from common.exceptions import custom_exception_handler

        class _Ctx(dict):
            pass

        response = custom_exception_handler(ObjectDoesNotExist(), _Ctx())
        assert response is not None, "the handler must map the Django shape"
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.data["error"]["code"] == "not_found"
