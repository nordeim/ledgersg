"""P95 — the GST deregistration guard goes live (audit A12).

The 2026-12-05 independent audit (finding A12, Medium, **Verified by
grep**) showed ``document_service.py:760`` guards on
``getattr(org, "gst_dereg_date", None)`` — but no such column exists
anywhere in the schema or the models: a deregistered business can still
issue GST invoices because the guard is dead code that silently
no-ops.

The fix (T8): ``core.organisation`` gains ``gst_dereg_date DATE``
(nullable; schema v1.2.6), the model mirrors it, and the guard becomes
live — an invoice dated after the deregistration date cannot charge
GST.
"""

import uuid
from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import TaxCode
from apps.invoicing.services.document_service import DocumentService
from common.exceptions import ValidationError
from tests.conftest import create_test_contact


@pytest.fixture
def dereg_org(test_organisation):
    test_organisation.gst_registered = True
    test_organisation.gst_reg_number = "M90123456X"
    test_organisation.gst_reg_date = date(2020, 1, 1)
    test_organisation.gst_dereg_date = date(2024, 6, 30)
    test_organisation.save()
    return test_organisation


def _sr_tax_code(org):
    return TaxCode.objects.create(
        org=org,
        code=f"SR{uuid.uuid4().hex[:4]}",
        name="SR",
        description="Standard rated",
        rate=Decimal("0.09"),
        is_gst_charged=True,
        is_input=False,
        is_output=True,
        is_claimable=True,
        is_active=True,
        effective_from=date(2024, 1, 1),
        f5_supply_box=1,
        f5_tax_box=6,
    )


def _gst_invoice_lines(tax_code, accounts):
    return [
        {
            "description": "post-dereg service",
            "quantity": 1,
            "unit_price": Decimal("100.00"),
            "tax_code_id": str(tax_code.id),
            "account_id": str(accounts["4000"].id),
        }
    ]


@pytest.mark.django_db
def test_org_model_has_gst_dereg_date(dereg_org):
    """RED for A12: the column exists on the model (and therefore the
    schema — the getattr guard today reads a field that does not
    exist)."""
    assert dereg_org.gst_dereg_date == date(2024, 6, 30)


@pytest.mark.django_db
def test_schema_has_gst_dereg_date(dereg_org):
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_schema = 'core' AND table_name = 'organisation' "
            "AND column_name = 'gst_dereg_date'"
        )
        assert cursor.fetchone() is not None, (
            "core.organisation must carry gst_dereg_date (schema v1.2.6)"
        )


@pytest.mark.django_db
def test_no_gst_after_deregistration(dereg_org, test_accounts):
    """RED for A12: an invoice dated AFTER the deregistration date is
    rejected from charging GST (the guard is live, not getattr-dead)."""
    contact = create_test_contact(dereg_org)
    tax_code = _sr_tax_code(dereg_org)

    with pytest.raises(ValidationError, match="deregistration"):
        DocumentService.create_document(
            org_id=dereg_org.id,
            document_type="SALES_INVOICE",
            contact_id=contact.id,
            issue_date=date(2024, 11, 15),
            due_date=date(2024, 12, 31),
            lines=_gst_invoice_lines(tax_code, test_accounts),
        )


@pytest.mark.django_db
def test_gst_allowed_before_deregistration(dereg_org, test_accounts):
    """The guard is a boundary, not a wall: an invoice dated BEFORE the
    deregistration date still charges GST normally."""
    contact = create_test_contact(dereg_org)
    tax_code = _sr_tax_code(dereg_org)

    document = DocumentService.create_document(
        org_id=dereg_org.id,
        document_type="SALES_INVOICE",
        contact_id=contact.id,
        issue_date=date(2024, 3, 15),
        due_date=date(2024, 4, 15),
        lines=_gst_invoice_lines(tax_code, test_accounts),
    )
    assert document.status in ("DRAFT", "ISSUED", "APPROVED")
