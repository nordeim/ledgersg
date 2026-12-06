"""Provision the P109 screenshot throwaway org (the F5 apportionment surface).

Registers a throwaway owner (ORM — the dev DB), creates their org with
the full seed (CoA + calendar FY + tax codes + document sequences via
``create_organisation``), and provisions the P109 read surface:

the standard-method fixture in a QUIET month (November 2026 — the
org's only documents are this script's): a standard-rated supply
(SR 1,000 + 90) + an exempt supply (ES 650) + a residual purchase
(TX-RE 100 + 9) whose computed F5 carries the P109 apportionment card
— the residual pool 9.00, the WHOLE-percent recovery rate 61
(taxable 1,000 / total 1,650 → 60.6% → 61 per IRAS para 7.2), the
apportioned claim 5.49 feeding Box 7, and Box 5 carrying the residual
purchase (the TX-E contrast).

Demo org is never touched. Mirrors scripts/provision_p108_screenshot.py.
"""

import datetime
import os
import sys

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "apps", "backend"))
)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

import django  # noqa: E402

django.setup()

from apps.core.models import AppUser, Contact  # noqa: E402
from apps.core.services.organisation_service import create_organisation  # noqa: E402
from apps.gst.services import GSTReturnService  # noqa: E402
from apps.invoicing.services import DocumentService  # noqa: E402

STAMP = os.environ.get("P109_STAMP") or datetime.datetime.now().strftime("%H%M%S")
OWNER_EMAIL = f"p109-owner-{STAMP}@ledgersg.sg"
OWNER_PASSWORD = "P109-Owner-Pw-K8wq3"

QUIET_MONTH = "2026-11"  # the org's only documents are this script's


def _account(org, code):
    from apps.core.models import Account

    return Account.objects.get(org=org, code=code)


def _tax_code(org, code):
    from apps.core.models import TaxCode

    return TaxCode.objects.get(org=org, code=code)


def _ensure_txre_code(org):
    """The org-creation seed stops at the 8 core codes — the TX-RE
    residual row is schema-seeded as a SYSTEM row (org_id NULL). This
    fixture mirrors the schema's own TX-RE seed row as an ORG-scoped
    copy (rate 9%, input, NON-claimable, residual, purchase Box 5 /
    tax Box 7) so the residual pool + the standard-method rate compute
    and the card renders."""
    from decimal import Decimal

    from apps.core.models import TaxCode

    if TaxCode.objects.filter(org=org, code="TX-RE").exists():
        return
    return TaxCode.objects.create(
        org=org,
        code="TX-RE",
        name="Residual Input Tax (Apportioned)",
        description="Residual Input Tax (Apportioned)",
        rate=Decimal("0.09"),
        is_gst_charged=True,
        is_input=True,
        is_output=False,
        is_claimable=False,
        is_reverse_charge=False,
        is_residual_input_tax=True,
        f5_supply_box=None,
        f5_purchase_box=5,
        f5_tax_box=7,
        is_active=True,
        effective_from=datetime.date(2024, 1, 1),
    )


def _contact(org, name, contact_type):
    return Contact.objects.create(
        org=org,
        name=name,
        contact_type=contact_type,
        is_customer=contact_type in ("CUSTOMER", "BOTH"),
        is_supplier=contact_type in ("SUPPLIER", "BOTH"),
        email=f"{name.lower().replace(' ', '-')}-{STAMP}@example.com",
        phone="91234567",
        payment_terms_days=30,
    )


def _issue(org, user, contact, doc_type, issue_date, reference, account, tax_code, amount):
    document = DocumentService.create_document(
        org.id,
        document_type=doc_type,
        contact_id=contact.id,
        issue_date=issue_date,
        reference=reference,
        notes="P109 capture fixture",
        lines=[
            {
                "account_id": account.id,
                "description": f"P109 capture — {reference}",
                "quantity": "1.0000",
                "unit_price": amount,
                "tax_code_id": tax_code.id,
            }
        ],
    )
    return DocumentService.approve_document(org.id, document.id, user)


def main() -> None:
    owner = AppUser.objects.create_user(
        email=OWNER_EMAIL,
        password=OWNER_PASSWORD,
        full_name="P109 Capture Owner",
    )
    org = create_organisation(
        user=owner,
        name="P109 Capture Org",
        legal_name="P109 Capture Org Pte Ltd",
        uen=f"P109{STAMP}",
        gst_registered=True,
        gst_reg_number="M904{STAMP}A".format(STAMP=STAMP[:5]),
        gst_reg_date=datetime.date(2026, 1, 1),
        fy_start_month=1,
    )

    # the standard-method fixture (November — the quiet month)
    revenue = _account(org, "4000")
    expense = _account(org, "6100")
    sr = _tax_code(org, "SR")
    es = _tax_code(org, "ES")
    txre = _ensure_txre_code(org)

    customer = _contact(org, "P109 Supplies Customer", "CUSTOMER")
    _issue(
        org, owner, customer, "SALES_INVOICE", datetime.date(2026, 11, 15),
        "P109-SR", revenue, sr, "1000.0000",
    )
    _issue(
        org, owner, customer, "SALES_INVOICE", datetime.date(2026, 11, 15),
        "P109-ES", revenue, es, "650.0000",
    )

    supplier = _contact(org, "P109 Residual Supplier", "SUPPLIER")
    _issue(
        org, owner, supplier, "PURCHASE_INVOICE", datetime.date(2026, 11, 15),
        "P109-TXRE", expense, txre, "100.0000",
    )

    period = GSTReturnService.create_return_periods(
        org.id, "MONTHLY", datetime.date(2026, 11, 1), periods=1
    )[0]
    gst_return = GSTReturnService.generate_f5(org.id, period.id, force_recalculate=True)

    # the fixture contract: the standard method at work
    assert gst_return.residual_input_tax == __import__("decimal").Decimal("9.0000"), (
        f"residual pool: {gst_return.residual_input_tax}"
    )
    assert gst_return.apportionment_rate == 61, (
        f"recovery rate: {gst_return.apportionment_rate}"
    )
    assert gst_return.apportioned_input_tax == __import__("decimal").Decimal("5.49"), (
        f"apportioned: {gst_return.apportioned_input_tax}"
    )

    print(f"P109_OWNER_EMAIL={OWNER_EMAIL}")
    print(f"P109_OWNER_PASSWORD={OWNER_PASSWORD}")
    print(f"P109_ORG_ID={org.id}")
    print(f"P109_F5_RETURN_ID={gst_return.id}")


if __name__ == "__main__":
    main()
