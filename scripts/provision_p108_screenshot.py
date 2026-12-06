"""Provision the P108 screenshot throwaway org (the F5 statutory surfaces).

Registers a throwaway owner (ORM — the dev DB), creates their org with
the full seed (CoA + calendar FY + tax codes + document sequences via
``create_organisation``), and provisions the P108 read surfaces:

1. the F5 statutory-notes pair in a QUIET month (November 2026 — the
   org's only documents are this script's): an exempt supply (ES —
   Box 3) + a reverse-charge purchase (RS — Box 14 + the self-charge
   pair) whose computed F5 carries BOTH the apportionment warning
   (box3 > 0 AND box14 > 0 — the partially-exempt population) AND the
   de-minimis flag (the RC self-charge nets box6 == box7 → net GST 0
   < S$5) — the reports page's F5 chips;
2. the deposit-funded invoice — issued 2026-12-05 with a payment
   received 2026-11-28 allocated against it: the P108/A3 earlier-of
   move pulls the tax point back to the payment date, so the invoice
   detail renders the Tax Point line (the deposit case).

Demo org is never touched. Mirrors scripts/provision_p107_screenshot.py.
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

from apps.banking.services import PaymentService  # noqa: E402
from apps.core.models import AppUser, BankAccount, Contact  # noqa: E402
from apps.core.services.organisation_service import create_organisation  # noqa: E402
from apps.gst.services import GSTReturnService  # noqa: E402
from apps.invoicing.services import DocumentService  # noqa: E402

STAMP = os.environ.get("P108_STAMP") or datetime.datetime.now().strftime("%H%M%S")
OWNER_EMAIL = f"p108-owner-{STAMP}@ledgersg.sg"
OWNER_PASSWORD = "P108-Owner-Pw-K7tq"

QUIET_MONTH = "2026-11"  # the org's only documents are this script's


def _account(org, code):
    from apps.core.models import Account

    return Account.objects.get(org=org, code=code)


def _tax_code(org, code):
    from apps.core.models import TaxCode

    return TaxCode.objects.get(org=org, code=code)


def _ensure_rc_code(org):
    """The org-creation seed stops at the 8 core codes — the RC (RS) row
    is bootstrap-substrate-only. This fixture mirrors the schema's own
    RS seed row (rate 9%, input, claimable, reverse charge, purchase
    Box 5 / tax Box 7) so the Box-14 self-charge pair computes."""
    from decimal import Decimal

    from apps.core.models import TaxCode

    if TaxCode.objects.filter(org=org, code="RS").exists():
        return
    return TaxCode.objects.create(
        org=org,
        code="RS",
        name="Reverse Charge (9%)",
        description="Reverse Charge (9%)",
        rate=Decimal("0.09"),
        is_gst_charged=True,
        is_input=True,
        is_output=False,
        is_claimable=True,
        is_reverse_charge=True,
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
        notes="P108 capture fixture",
        lines=[
            {
                "account_id": account.id,
                "description": f"P108 capture — {reference}",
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
        full_name="P108 Capture Owner",
    )
    org = create_organisation(
        user=owner,
        name="P108 Capture Org",
        legal_name="P108 Capture Org Pte Ltd",
        uen=f"P108{STAMP}",
        gst_registered=True,
        gst_reg_number="M903{STAMP}A".format(STAMP=STAMP[:5]),
        gst_reg_date=datetime.date(2026, 1, 1),
        fy_start_month=1,
    )

    # 1. the F5 statutory-notes pair (November — the quiet month)
    revenue = _account(org, "4000")
    expense = _account(org, "6100")
    es = _tax_code(org, "ES")
    rs = _ensure_rc_code(org)

    customer = _contact(org, "P108 Exempt Customer", "CUSTOMER")
    _issue(
        org, owner, customer, "SALES_INVOICE", datetime.date(2026, 11, 15),
        "P108-ES", revenue, es, "100.0000",
    )

    supplier = _contact(org, "P108 RC Supplier", "SUPPLIER")
    _issue(
        org, owner, supplier, "PURCHASE_INVOICE", datetime.date(2026, 11, 15),
        "P108-RS", expense, rs, "50.0000",
    )

    period = GSTReturnService.create_return_periods(
        org.id, "MONTHLY", datetime.date(2026, 11, 1), periods=1
    )[0]
    gst_return = GSTReturnService.generate_f5(org.id, period.id, force_recalculate=True)

    # 2. the deposit-funded invoice (the tax-point move surface)
    bank_gl = _account(org, "1100")
    bank = BankAccount.objects.create(
        org=org,
        gl_account=bank_gl,
        account_name="P108 Capture Operating",
        bank_name="Test Bank",
        account_number="001-234-567",
        currency="SGD",
        paynow_type=None,
        is_active=True,
    )
    deposit_customer = _contact(org, "P108 Deposit Customer", "CUSTOMER")
    deposit_invoice = _issue(
        org, owner, deposit_customer, "SALES_INVOICE", datetime.date(2026, 12, 5),
        "P108-DEPOSIT", revenue, _tax_code(org, "SR"), "1000.0000",
    )
    payment = PaymentService.create_received(
        org.id,
        data={
            "contact_id": str(deposit_customer.id),
            "bank_account_id": str(bank.id),
            "payment_date": "2026-11-28",  # BEFORE the 12-05 issue date
            "amount": "1090.00",
            "currency": "SGD",
            "exchange_rate": "1.000000",
            "payment_method": "BANK_TRANSFER",
        },
        user_id=owner.id,
    )
    PaymentService.allocate(
        org.id,
        payment.id,
        allocations=[
            {"document_id": str(deposit_invoice.id), "allocated_amount": "1090.00"}
        ],
        user_id=owner.id,
    )

    print(f"P108_OWNER_EMAIL={OWNER_EMAIL}")
    print(f"P108_OWNER_PASSWORD={OWNER_PASSWORD}")
    print(f"P108_ORG_ID={org.id}")
    print(f"P108_F5_RETURN_ID={gst_return.id}")
    print(f"P108_DEPOSIT_INVOICE_ID={deposit_invoice.id}")
    print(f"P108_DEPOSIT_INVOICE_NUMBER={deposit_invoice.document_number}")


if __name__ == "__main__":
    main()
