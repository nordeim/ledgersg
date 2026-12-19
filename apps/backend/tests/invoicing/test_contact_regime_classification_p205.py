"""P205 — the counterparty-classification seam: the P203 monitors' own
input columns become OPERABLE through the API.

The measured gap (the P201/R5-M2 silent-drop class, this session's own
find at the P204 tree): ``compute_rc_liability`` reads
``c.is_gst_registered = FALSE`` (the counterparty test) and
``compute_ovr_liability`` reads ``c.country = 'SG' AND
c.is_gst_registered = FALSE`` (the §3.2 B2C test) — but neither write
serializer declares the model's own classification column:

- ``ContactCreateSerializer`` carries NO ``is_gst_registered`` and NO
  ``gst_reg_number`` (the create/PATCH asymmetry — the PATCH accepts
  the number);
- ``ContactUpdateSerializer`` carries ``gst_reg_number`` but NOT
  ``is_gst_registered`` — DRF silently drops the flag, so a
  GST-registered B2B customer created through the API carries the
  model default FALSE forever, its REMOTE_SERVICE sales inflate the
  OVR B2C slice, and the operator has NO surface to correct it.

The fix (the P201 ``contact_type`` precedent's own shape): the write
surfaces finally EXPOSE the column — additive, absent keeps every
documented default (zero drift) — with the honest derivation: a
non-empty ``gst_reg_number`` derives ``is_gst_registered=True`` when
the flag is ABSENT from the payload (the number IS the registration
evidence); an EXPLICIT flag always wins (the cancelled-registration
edge: a number on file with the counterparty deregistered stays
operator-owned).

The sibling silent miss: ``create_contact`` normalises
``country.upper()`` but ``update_contact``'s setattr loop passes the
raw value — a PATCH ``{"country": "sg"}`` persists ``'sg'`` and the
OVR belonging test (``c.country = 'SG'``) misses it silently. The
service normalises both paths (the single-writer doctrine).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone
from rest_framework import status

from apps.core.models import InvoiceLine, Organisation, Role, UserOrganisation
from apps.gst.services.regime_monitor_service import compute_registration_liability
from apps.invoicing.serializers import (
    ContactCreateSerializer,
    ContactUpdateSerializer,
)
from apps.invoicing.services import ContactService
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

OVR_B2C_THRESHOLD = Decimal("100000")


def _hex() -> str:
    return uuid.uuid4().hex[:6]


def _seed_ar_account(org: Organisation) -> None:
    """The P6/F-6 doctrine: ``create_contact`` resolves the default AR
    control account (code 1200) at creation — the conftest's
    ``test_accounts`` mirror, scoped to this module's own orgs (the
    customer-create path's own requirement)."""
    from apps.core.models import Account

    Account.objects.create(
        org=org, code="1200", name="Accounts Receivable",
        account_type="ASSET_CURRENT", is_system=True, is_active=True,
    )


def _member_and_org() -> tuple[Any, Organisation]:
    """The p11 pattern: an Owner member wired to a fresh org — the
    endpoints are member-only writes."""
    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p205_{_hex()}@example.com",
        full_name="P205 Tester",
        is_active=True,
    )
    org = Organisation.objects.create(
        name=f"p205-org-{_hex()}",
        uen=f"T{uuid.uuid4().hex[:9].upper()}",
        entity_type="PRIVATE_LIMITED",
    )
    owner_role = Role.objects.create(
        org=org, name="Owner", description="Full access",
        can_manage_org=True, can_manage_users=True, can_manage_coa=True,
        can_create_invoices=True, can_approve_invoices=True,
        can_void_invoices=True, can_create_journals=True,
        can_manage_banking=True, can_file_gst=True,
        can_view_reports=True, can_export_data=True, is_system=True,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=owner_role, is_default=True,
        invited_at=timezone.now(), accepted_at=timezone.now(),
    )
    return user, org


def _client(user: Any) -> Any:
    from rest_framework.test import APIClient
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


# ---------------------------------------------------------------------------
# 1. the serializer rows (the P201 pattern — validated_data is the seam)
# ---------------------------------------------------------------------------


class TestTheCreateSurfaceP205:
    def test_the_create_derives_the_flag_from_the_number(self) -> None:
        """RED: the pre-fix serializer declares no ``is_gst_registered``
        and no ``gst_reg_number`` — the number is dropped and the flag
        never derives."""
        serializer = ContactCreateSerializer(
            data={"name": "P205 Numbered", "gst_reg_number": "M12345678X"}
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["gst_reg_number"] == "M12345678X"
        assert serializer.validated_data["is_gst_registered"] is True, (
            "the number IS the registration evidence — the absent flag "
            "derives from it (the P201 contact_type mapping's own shape)"
        )

    def test_the_explicit_flag_wins_over_the_number(self) -> None:
        """The cancelled-registration edge: a number on file with the
        counterparty deregistered — the operator's explicit word wins;
        the derivation NEVER overrides it."""
        serializer = ContactCreateSerializer(
            data={
                "name": "P205 Cancelled",
                "gst_reg_number": "M87654321W",
                "is_gst_registered": False,
            }
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_gst_registered"] is False, (
            "an EXPLICIT flag always wins — the number never forces it"
        )

    def test_the_explicit_true_flag_rides(self) -> None:
        serializer = ContactCreateSerializer(
            data={"name": "P205 Explicit", "is_gst_registered": True}
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_gst_registered"] is True

    def test_absent_keys_keep_the_documented_default(self) -> None:
        """The zero-drift row: an ordinary POST (the pre-P205 client)
        keeps today's behaviour — no flag in validated_data, the model
        default FALSE holds at creation."""
        serializer = ContactCreateSerializer(data={"name": "P205 Plain"})
        assert serializer.is_valid(), serializer.errors
        assert "is_gst_registered" not in serializer.validated_data, (
            "absent stays absent — the model default is the writer's "
            "own seam, never a serializer-side guess"
        )
        assert "gst_reg_number" not in serializer.validated_data


class TestTheUpdateSurfaceP205:
    def test_the_update_declares_the_flag(self) -> None:
        """RED: the pre-fix update serializer drops the flag — the
        operator's classification PATCH is silently ignored."""
        serializer = ContactUpdateSerializer(data={"is_gst_registered": True})
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_gst_registered"] is True

    def test_the_update_derives_the_flag_from_the_number(self) -> None:
        """A PATCH carrying only the number derives the flip (the
        number-on-file contact becomes registered — the monitors' read
        is corrected by the operator's own evidence)."""
        serializer = ContactUpdateSerializer(data={"gst_reg_number": "M11223344Y"})
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_gst_registered"] is True, (
            "the number alone derives the flag — the update path mirrors "
            "the create path's own derivation"
        )

    def test_the_update_explicit_flag_wins(self) -> None:
        serializer = ContactUpdateSerializer(
            data={"gst_reg_number": "M99887766Z", "is_gst_registered": False}
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_gst_registered"] is False

    def test_the_update_number_clear_derives_nothing(self) -> None:
        """Clearing the number never touches the flag (the operator
        may know the registration without the number at hand — and a
        cleared number does not deregister the counterparty)."""
        serializer = ContactUpdateSerializer(data={"gst_reg_number": ""})
        assert serializer.is_valid(), serializer.errors
        assert "is_gst_registered" not in serializer.validated_data


# ---------------------------------------------------------------------------
# 2. the API rows (the p11 pattern — the endpoint is the seam)
# ---------------------------------------------------------------------------


class TestTheContactEndpointsP205:
    def test_create_persists_the_flag_and_the_number(self) -> None:
        user, org = _member_and_org()
        _seed_ar_account(org)
        client = _client(user)
        response = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/",
            {
                "name": "P205 B2B Customer",
                "contact_type": "CUSTOMER",
                "country": "SG",
                "gst_reg_number": "M12345678X",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED, response.data
        contact_id = response.data["id"]
        detail = client.get(f"/api/v1/{org.id}/invoicing/contacts/{contact_id}/")
        assert detail.data["gst_reg_number"] == "M12345678X", (
            "the create/PATCH asymmetry closed — the number is creatable"
        )
        assert detail.data["is_gst_registered"] is True, (
            "the monitors' counterparty column is operable at creation "
            "(the derivation from the operator's own number)"
        )

    def test_patch_flips_the_classification(self) -> None:
        user, org = _member_and_org()
        contact = create_test_contact(
            org, contact_type="CUSTOMER", is_gst_registered=False,
            country="SG", is_customer=True, is_supplier=False,
        )
        client = _client(user)
        response = client.patch(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/",
            {"is_gst_registered": True},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert response.data["is_gst_registered"] is True, (
            "the classification PATCH persists — the operator can "
            "correct the monitors' read through the API"
        )

    def test_patch_country_normalises_uppercase(self) -> None:
        """The silent miss: the pre-fix update path persists ``'sg'``
        raw — the OVR belonging test (``c.country = 'SG'``) then misses
        the contact forever."""
        user, org = _member_and_org()
        contact = create_test_contact(
            org, contact_type="CUSTOMER", is_gst_registered=False,
            country="SG", is_customer=True, is_supplier=False,
        )
        client = _client(user)
        response = client.patch(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/",
            {"country": "sg"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        contact.refresh_from_db()
        assert contact.country == "SG", (
            "the update path normalises exactly like the create path "
            "(the single-writer doctrine) — a lowercase PATCH must "
            "never silently de-classify the belonging test"
        )

    def test_the_list_row_carries_the_flag(self) -> None:
        """The badge's carrier: the list serializer's Meta row (the
        detail already carries it)."""
        user, org = _member_and_org()
        create_test_contact(
            org, contact_type="CUSTOMER", is_gst_registered=True,
            country="SG", is_customer=True, is_supplier=False,
            name="P205 Registered Row",
        )
        create_test_contact(
            org, contact_type="CUSTOMER", is_gst_registered=False,
            country="SG", is_customer=True, is_supplier=False,
            name="P205 Plain Row",
        )
        client = _client(user)
        response = client.get(f"/api/v1/{org.id}/invoicing/contacts/")
        assert response.status_code == status.HTTP_200_OK
        rows = {row["name"]: row for row in response.data["results"]}
        assert rows["P205 Registered Row"]["is_gst_registered"] is True
        assert rows["P205 Plain Row"]["is_gst_registered"] is False


# ---------------------------------------------------------------------------
# 3. the monitor-effect rows (the seam's end-to-end proof)
# ---------------------------------------------------------------------------


def _regime_org(regime: str, member: Any) -> Organisation:
    org = Organisation.objects.create(
        name=f"p205-{regime}-{_hex()}",
        uen=f"T{uuid.uuid4().hex[:9].upper()}",
        entity_type="PARTNERSHIP",
    )
    Organisation.objects.filter(id=org.id).update(gst_registration_regime=regime)
    org.refresh_from_db()
    owner_role = Role.objects.create(
        org=org, name="Owner", description="Full access",
        can_manage_org=True, can_manage_users=True, can_manage_coa=True,
        can_create_invoices=True, can_approve_invoices=True,
        can_void_invoices=True, can_create_journals=True,
        can_manage_banking=True, can_file_gst=True,
        can_view_reports=True, can_export_data=True, is_system=True,
    )
    UserOrganisation.objects.create(
        user=member, org=org, role=owner_role, is_default=False,
        invited_at=timezone.now(), accepted_at=timezone.now(),
    )
    return org


def _flagged_b2c_sale(
    org: Organisation,
    contact: Any,
    tax_code: Any,
    account: Any,
    net: Decimal,
    *,
    on: date = date(2026, 10, 1),
    supply_class: str = "REMOTE_SERVICE",
) -> None:
    doc = create_test_invoice(
        org, contact, document_type="SALES_INVOICE",
        issue_date=on, due_date=on + timedelta(days=30),
        status="APPROVED", total_excl=net, gst_total=Decimal("0.00"),
        total_incl=net,
        document_number=f"SI-P205-{_hex()}",
        currency="SGD", supply_class=supply_class,
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p205-remote",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate or Decimal("0"),
        line_amount=net, gst_amount=Decimal("0.00"), total_amount=net,
        base_line_amount=net,
    )


def _flagged_import(
    org: Organisation,
    contact: Any,
    tax_code: Any,
    account: Any,
    net: Decimal,
    *,
    on: date = date(2025, 6, 15),
    supply_class: str = "IMPORTED_SERVICE",
) -> None:
    doc = create_test_invoice(
        org, contact, document_type="PURCHASE_INVOICE",
        issue_date=on, due_date=on + timedelta(days=30),
        status="APPROVED", total_excl=net, gst_total=Decimal("0.00"),
        total_incl=net,
        document_number=f"PUR-P205-{_hex()}",
        currency="SGD", supply_class=supply_class,
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p205-import",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate or Decimal("0"),
        line_amount=net, gst_amount=Decimal("0.00"), total_amount=net,
        base_line_amount=net,
    )


class TestTheMonitorEffectP205:
    def test_the_ovr_slice_reads_the_patched_classification(
        self, test_tax_codes: dict[str, Any], test_accounts: dict[str, Any]
    ) -> None:
        """The seam's end-to-end proof (OVR): a REMOTE_SERVICE sale to
        a non-registered SG contact feeds the B2C slice; the SAME
        contact PATCHed registered through the API drops OUT — the
        §3.2 B2C test's own columns are operable through the
        documented API."""
        user, _ = _member_and_org()
        org = _regime_org("OVR", user)
        customer = create_test_contact(
            org, contact_type="CUSTOMER", is_gst_registered=False,
            country="SG", is_customer=True, is_supplier=False,
        )
        _flagged_b2c_sale(
            org, customer, test_tax_codes["TX"], test_accounts["6100"],
            OVR_B2C_THRESHOLD + Decimal("10000"),
        )
        body = compute_registration_liability(org.id, date(2026, 12, 13))
        assert Decimal(str(body["b2c_remote_lvg_12m"])) > OVR_B2C_THRESHOLD, (
            "the non-registered SG contact's remote sale feeds the slice"
        )

        # the operator's correction — through the API, the seam this wave
        # closes (the pre-fix PATCH silently dropped the flag).
        client = _client(user)
        response = client.patch(
            f"/api/v1/{org.id}/invoicing/contacts/{customer.id}/",
            {"is_gst_registered": True, "gst_reg_number": "M90123456K"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        after = compute_registration_liability(org.id, date(2026, 12, 13))
        assert Decimal(str(after["b2c_remote_lvg_12m"])) == Decimal("0.00"), (
            "the registered counterparty's sale is B2B — the §3.2 test "
            "excludes it, and the correction is OPERABLE through the API"
        )

    def test_the_rc_assessable_reads_the_patched_classification(
        self, test_tax_codes: dict[str, Any], test_accounts: dict[str, Any]
    ) -> None:
        """The seam's end-to-end proof (RC): the counterparty test's
        own column is operable — a PATCHed-registered supplier drops
        out of the imported-services assessable."""
        user, _ = _member_and_org()
        org = _regime_org("RC", user)
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", is_gst_registered=False,
            country="US", is_supplier=True, is_customer=False,
        )
        _flagged_import(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            Decimal("120000"),
        )
        body = compute_registration_liability(org.id, date(2026, 12, 13))
        assert Decimal(str(body["imported_services_cy"])) == Decimal("120000")

        client = _client(user)
        response = client.patch(
            f"/api/v1/{org.id}/invoicing/contacts/{supplier.id}/",
            {"gst_reg_number": "M91234567L"},  # the number alone derives
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        after = compute_registration_liability(org.id, date(2026, 12, 13))
        assert Decimal(str(after["imported_services_cy"])) == Decimal("0.00"), (
            "the registered counterparty's purchase is out of the RC "
            "scope — and the number alone derives the flip"
        )

    def test_the_service_normalises_country_on_both_paths(self) -> None:
        """The service-level twin of the endpoint row: the single-writer
        seam normalises the create path (today) AND the update path
        (the fix)."""
        user, org = _member_and_org()
        _seed_ar_account(org)
        created = ContactService.create_contact(
            org_id=org.id, name="P205 Lower Create", country="my",
            is_customer=True, is_supplier=False,
        )
        assert created.country == "MY"
        ContactService.update_contact(org.id, created.id, country="sg")
        created.refresh_from_db()
        assert created.country == "SG", (
            "the update path matches the create path's normalisation"
        )
