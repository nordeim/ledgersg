"""P336 / Wave D1 (PRI-01) — "ONE typed envelope everywhere", the
RENDERED half.

The API contract: every typed refusal renders
``{"error": {"code", "message", "details"}}`` with ``details`` ALWAYS
present (``{}`` when the refusal carries none). The P334 wave taught
``_typed_envelope`` and the DRF handler that shape; the P335 AST pin
then flagged only ``ast.Attribute``-valued literals, so 24 hand-rolled
two-key literals (Name / Constant / Call valued) kept rendering WITHOUT
the key — members ×8, fiscal ×3, organisations ×2, peppol ×6, the pdpa
409, the same-site 403, the tenant middleware's two 403s and the DRF
handler's own 500 net.

The structural half lives in
``tests/security/test_p334_followthrough_p335.py`` (the extended AST
pin — RED on the pre-P336 tree with exactly those 24 sites). This
suite is the rendered half: through the real seams (HTTP where the arm
is reachable; the builder / the handler directly where it is not),
each converted refusal answers ``details: {}`` with its code, message
and status byte-identical to the pre-P336 body.

Not driven here, by design:
- the ``Organisation not found`` arms (organisations.py ×2,
  peppol/views.py ×2) sit behind a lookup the tenant middleware's own
  membership gate makes unreachable over HTTP (a non-member is refused
  403 before the view runs) — the AST pin owns them;
- ``apps/core/views/auth.py`` ×7 is the A-wave's module (reported,
  exempted in the pin with a self-expiring ratchet);
- the pdpa 409's top-level payload rides its own HTTP proof
  (``test_pdpa_erase_payments_gate_p130.py`` — extended with the
  ``details`` assertion).

P337 (I5) adds the one body the P336 sweep never saw — the bank
transaction import's PLAIN-STRING ``{"error": "CSV file is required."}``
400 (not a two-key literal, so the AST pin had nothing to flag): it
rides the typed envelope now, pinned here through HTTP (``d1i``).

P338 (the register's C1) adds the two the whole family never saw —
plain-STRING ``error`` values (the P335/P336 pins hunt the two-key
DICT literal; a string-valued ``error`` key was invisible to every
sweep): the deprecated payment-create refusal (``d1j`` — the hint
rides ``details``) and the journal validate-entry report's ``error``
key (pinned in its own workflow file — a 200 REPORT body, not a
refusal).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any
from uuid import uuid4

import pytest
from django.test import RequestFactory
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, GSTReturn, Organisation, Role, UserOrganisation
from tests.conftest import mint_refresh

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


def _client(user: AppUser) -> APIClient:
    client = APIClient()
    refresh = mint_refresh(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _viewer_org() -> tuple[AppUser, Organisation]:
    """A factor-less Viewer and their org (the P210 probe's own shape)."""
    user = AppUser.objects.create(
        id=uuid4(),
        email=f"p336d1_{uuid4().hex[:8]}@example.com",
        full_name="P336 D1 Viewer",
        is_active=True,
        email_verified_at=timezone.now(),
    )
    org = Organisation.objects.create(
        name=f"P336 D1 Org {uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )
    role = Role.objects.create(org=org, name="Custom", description="p336 probe", **VIEWER)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return user, org


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 3, 31),
        filing_due_date=date(2026, 4, 30),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
    )


def _error(response: Any) -> dict[str, Any]:
    assert response.status_code >= 400, response.content
    body: dict[str, Any] = response.json()
    error: dict[str, Any] = body["error"]
    return error


class TestTheViewLiteralsCarryDetails:
    def test_d1a_the_members_permission_refusal(self) -> None:
        """members.py — the ``CanManageUsers`` gate's hand-rolled 403
        (seven literal sites in the module): the Viewer's invite POST
        answers the same code and message, now with ``details``."""
        user, org = _viewer_org()
        response = _client(user).post(f"/api/v1/{org.id}/members/", {}, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN, response.content
        assert _error(response) == {
            "code": "permission_denied",
            "message": "You do not have permission to manage members.",
            "details": {},
        }

    def test_d1b_the_fiscal_not_found_arms(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        """fiscal.py — the three ``DoesNotExist`` arms (year close,
        period close, period open): a well-formed but unknown id
        answers the typed 404 with ``details``."""
        ghost = uuid4()
        cases = (
            (
                f"/api/v1/{test_organisation.id}/fiscal-years/{ghost}/close/",
                "Fiscal year not found",
            ),
            (
                f"/api/v1/{test_organisation.id}/fiscal-periods/{ghost}/close/",
                "Fiscal period not found",
            ),
            (
                f"/api/v1/{test_organisation.id}/fiscal-periods/{ghost}/open/",
                "Fiscal period not found",
            ),
        )
        for url, message in cases:
            response = auth_client.post(url, {}, format="json")
            assert response.status_code == status.HTTP_404_NOT_FOUND, (url, response.content)
            assert _error(response) == {
                "code": "not_found",
                "message": message,
                "details": {},
            }, url

    def test_d1c_the_coverage_family_refusal(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        """peppol/views.py — the ``CoverageError`` arm (the family's own
        Exception, so the literal stays): the P256 c4 probe's
        ``SIDEWAYS`` direction answers the house envelope with
        ``details``."""
        ret = _make_return(test_organisation)
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/"
            f"?return_id={ret.id}",
            {
                "direction": "SIDEWAYS",
                "document_ref": "P336-D1-PROBE",
                "document_type": "INVOICE",
                "document_date": "2026-02-01",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.content
        error = _error(response)
        assert error["code"] not in (None, "", "internal_error"), error
        assert isinstance(error["message"], str) and error["message"]
        assert error["details"] == {}, error

    def test_d1d_the_coverage_invalid_submitted_at_refusal(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        """peppol/views.py — the evidence upgrade's hand-rolled
        ``coverage_invalid_submitted_at`` 400 (no exception context:
        the literal stays, carrying ``details``)."""
        ret = _make_return(test_organisation)
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/evidence/"
            f"?return_id={ret.id}",
            {
                "direction": "OUTWARD",
                "document_type": "INVOICE",
                "document_ref": "P336-D1-EVIDENCE",
                "evidence_ref": "IRAS-ACK-1",
                "submitted_at": "not-an-iso-datetime",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.content
        assert _error(response) == {
            "code": "coverage_invalid_submitted_at",
            "message": "The submitted_at must be an ISO datetime.",
            "details": {},
        }

    def test_d1i_the_bank_transaction_import_missing_file_400(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Any],
    ) -> None:
        """banking/views.py — the transactions import's missing-file 400
        (P337/I5: the LAST plain-string ``{"error": "…"}`` body in
        ``apps/``): a well-formed request with no ``file`` part answers
        the house envelope with a stable snake_case code and ``details``."""
        from apps.core.models import BankAccount

        account = BankAccount.objects.create(
            org=test_organisation,
            account_name="P337 Import Bank",
            account_number="p337-import-1",
            bank_name="P337 Import Bank",
            currency="SGD",
            gl_account=test_accounts["1200"],
            paynow_type=None,
            is_active=True,
        )
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/banking/bank-transactions/import/",
            {"bank_account_id": str(account.id)},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.content
        assert _error(response) == {
            "code": "csv_file_required",
            "message": "CSV file is required.",
            "details": {},
        }

    def test_d1j_the_deprecated_payment_create_refusal_is_typed(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        """banking/views.py — the deprecated payment-create refusal
        (P338, the register's C1): the plain-string ``{"error": <str>,
        "hint": <str>}`` 400 — a string-valued ``error`` key, the one
        shape every sweep missed — answers the house envelope now, the
        message byte-identical and the hint riding ``details``."""
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/banking/payments/", {}, format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.content
        assert _error(response) == {
            "code": "payment_create_deprecated",
            "message": "Use /payments/receive/ or /payments/make/ to create payments.",
            "details": {
                "hint": (
                    "POST to /payments/receive/ for customer payments, "
                    "/payments/make/ for supplier payments."
                ),
            },
        }


class TestTheNonViewSeamsCarryDetails:
    def test_d1e_the_cross_site_refusal(self) -> None:
        """_same_site.py — the Name-valued literal the P335 filter could
        not see (``CROSS_SITE_REQUEST_REFUSED`` / ``_REFUSAL_MESSAGE``):
        the builder's own 403 carries ``details``."""
        from apps.core.views._same_site import refuse_cross_site

        request = RequestFactory().post(
            "/api/v1/auth/login/", HTTP_SEC_FETCH_SITE="cross-site"
        )
        refusal = refuse_cross_site(request)
        assert refusal is not None
        assert refusal.status_code == status.HTTP_403_FORBIDDEN
        error: dict[str, Any] = refusal.data["error"]
        assert set(error) == {"code", "message", "details"}
        assert error["details"] == {}

    def test_d1f_the_tenant_middleware_inactive_org_403(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        """tenant_context.py — the P285 ``organisation_inactive`` 403 (a
        JsonResponse the middleware builds itself): ``details`` rides."""
        test_organisation.is_active = False
        test_organisation.save(update_fields=["is_active", "updated_at"])
        response = _client(test_user).post(
            f"/api/v1/{test_organisation.id}/fiscal-years/{uuid4()}/close/", {}, format="json"
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN, response.content
        error = _error(response)
        assert error["code"] == "organisation_inactive"
        assert error["details"] == {}, error

    def test_d1g_the_tenant_middleware_non_member_403(self, test_user: AppUser) -> None:
        """tenant_context.py — the ``unauthorized_org_access`` 403: an
        authenticated non-member meets the middleware's refusal, with
        ``details``."""
        foreign = Organisation.objects.create(
            name=f"P336 D1 Foreign Org {uuid4().hex[:6]}",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
        )
        response = _client(test_user).get(f"/api/v1/{foreign.id}/summary/")
        assert response.status_code == status.HTTP_403_FORBIDDEN, response.content
        assert _error(response) == {
            "code": "unauthorized_org_access",
            "message": "You do not have access to this organization",
            "details": {},
        }

    def test_d1h_the_drf_handler_500_net(self) -> None:
        """common/exceptions.py — the DRF handler's unhandled-exception
        net (the pre-P336 literal omitted the key the Django-level
        ``api_json_500`` already carried): one 500 shape, key for key."""
        from common.exceptions import custom_exception_handler

        response = custom_exception_handler(RuntimeError("p336-d1 boom"), {})
        assert response is not None
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.data == {
            "error": {
                "code": "internal_error",
                "message": "An internal server error occurred",
                "details": {},
            }
        }
