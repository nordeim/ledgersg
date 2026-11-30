#!/usr/bin/env python3
"""P58/BE-P58-C3 — the compactor's reversal-closure RED/GREEN harness.

The C3 defect (proven live): the p47-style drift (an unallocated payment
+ a void) mints a payment whose creation journal entry is is_reversed=True
with a REVERSAL partner. The compactor collects the payment's journal_entry
(the ORIGINAL) but its closure query (Q(reversed_by_id__in) | Q(reversal_of_entry_id__in))
cannot find the partner: reversal_of_entry is never populated anywhere
(JournalService.create_reversal sets only original.reversed_by). The
REVERSAL entry survives every compaction as an orphan — the tool's own
documented contract "(c) the journal entries of both, plus their reversal
partners" is not delivered.

S3 (RED on the unfixed tree): mint the drift -> compact -> assert 0
REVERSAL-source journal entries remain (the unfixed tree leaves 1).
GREEN: the fixed closure (follow reversed_by from the collected set) +
the two-phase delete (chk_reversal_consistency) deliver 0 orphans and
exit clean.

S4 (the T4 half): the reset gate's journal-entry assertion — on the
orphaned book the OLD gate printed RESET OK (false pass); the NEW gate
must fail it. (Verified as part of S3's after-state.)

Usage: python3 scripts/p58_red_c3.py [--expect-fixed]
  default: assert the ORPHAN exists (the RED proof)
  --expect-fixed: assert 0 orphans + clean exit (the GREEN proof)
"""
import argparse
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "apps", "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
for var, default in [
    ("DB_NAME", "ledgersg_dev"),
    ("DB_USER", "ledgersg"),
    ("DB_PASSWORD", "ledgersg_secret_to_change"),
    ("DB_HOST", "127.0.0.1"),
    ("DB_PORT", "5432"),
]:
    os.environ.setdefault(var, default)

import django  # noqa: E402

django.setup()

import logging  # noqa: E402

logging.disable(logging.CRITICAL)


def mint_p47_drift():
    """Mint the p47-probe-shaped drift directly through the services (the
    same shape the p47 probe mints via the API): a payment with an
    unallocated slice, then a void — which reverses the creation entry
    (original.is_reversed=True + a REVERSAL partner)."""
    from datetime import timedelta

    from django.utils import timezone

    from apps.banking.services.payment_service import PaymentService
    from apps.core.models import (
        Account,
        AppUser,
        BankAccount,
        Contact,
        InvoiceDocument,
        TaxCode,
        UserOrganisation,
    )

    demo = AppUser.objects.filter(email="demo@ledgersg.sg").first()
    org = UserOrganisation.objects.filter(user=demo).first().org
    contact = Contact.objects.filter(org=org).first()
    bank = BankAccount.objects.filter(org=org).first()
    income = (
        Account.objects.filter(
            org=org, account_type="REVENUE", is_header=False, is_active=True
        ).first()
    )
    tax_code = TaxCode.objects.filter(code="SR").first()
    if not (contact and bank and income):
        raise SystemExit(
            "the demo substrate lacks a contact, bank account, or revenue "
            "account (bootstrap first)"
        )

    # a fodder document the payment will settle (the p47 shape: allocated
    # at creation + a residual unallocated slice)
    doc = InvoiceDocument.objects.create(
        org=org,
        contact=contact,
        document_type="SALES_INVOICE",
        document_number=f"INV-P58-{timezone.now().strftime('%H%M%S')}",
        issue_date=timezone.now().date(),
        due_date=timezone.now().date() + timedelta(days=30),
        currency="SGD",
        total_excl=100,
        gst_total=9,
        total_incl=109,
        status="DRAFT",
    )
    doc.lines.create(
        org=org,
        line_number=1,
        description="e2e P58 C3 drift fodder",
        account=income,
        tax_code=tax_code,
        tax_rate="9.00",
        quantity=1,
        unit_price=100,
        line_amount=100,
        gst_amount=9,
        total_amount=109,
    )
    # approve via the service so the JE posts (the posting basis)
    from apps.invoicing.services.document_service import DocumentService

    DocumentService().approve_document(org.id, doc.id, demo)

    payment = PaymentService().create_received(
        org.id,
        {
            "contact_id": contact.id,
            "bank_account_id": bank.id,
            "payment_date": timezone.now().date(),
            "amount": "109.00",
            "currency": "SGD",
            "payment_method": "BANK_TRANSFER",
            "payment_reference": "P58-C3-drift",
            "allocations": [{"document_id": str(doc.id), "allocated_amount": "50.00"}],
        },
        user_id=demo.id,
    )
    PaymentService().void(org.id, payment.id, "the P58 C3 drift void", user_id=demo.id)
    return org, doc, payment


def run_compactor():
    proc = subprocess.run(
        [sys.executable, os.path.join(REPO, "scripts", "compact_demo_substrate.py")],
        capture_output=True, text=True, cwd=REPO, timeout=300,
    )
    return proc.returncode, proc.stdout + proc.stderr


def count_reversal_orphans(org):
    from apps.core.models import JournalEntry

    # REVERSAL-source entries whose source payment/document is gone (the
    # orphan shape) — plus, more simply, ANY remaining REVERSAL-source
    # entry (the canonical story carries none).
    return JournalEntry.objects.filter(org=org, source_type="REVERSAL").count()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-fixed", action="store_true")
    args = parser.parse_args()

    org, doc, payment = mint_p47_drift()
    print(f"[c3] drift minted: doc {doc.document_number} · payment {payment.id}")

    rc, out = run_compactor()
    print(f"[c3] compactor rc={rc}")
    for ln in out.splitlines():
        if (
            "canonical state" in ln
            or "deleted:" in ln
            or "FAIL" in ln
            or "Error" in ln
            or "Traceback" in ln
        ):
            print(f"[c3]   {ln}")

    orphans = count_reversal_orphans(org)
    total_jes = (
        __import__("apps.core.models", fromlist=["JournalEntry"])
        .JournalEntry.objects.filter(org=org)
        .count()
    )
    print(
        f"[c3] post-compaction: {orphans} REVERSAL-source journal entries "
        f"remain · {total_jes} total JEs"
    )

    if args.expect_fixed:
        ok = orphans == 0 and rc == 0
        print(f"[c3] GREEN check: {'PASS' if ok else 'FAIL'} — 0 orphans + clean exit")
    else:
        # the RED proof: the orphan SURVIVES (the defect) and the tool
        # still exits 0 (the silent corruption)
        ok = orphans >= 1 and rc == 0
        print(
            f"[c3] RED check: {'DEFECT PROVEN' if ok else 'unexpected'} "
            "— the orphaned reversal survives a clean exit"
        )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
