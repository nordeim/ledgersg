"""P318 / Wave B — the ORM retention-mirror family (the 2026-12-27
audit reports 1/2/4's H-04, report 3's H-05, validated at source
this session).

The pre-fix posture (confirmed on the P317 tree):

- the v1.2.103 rung moved ``gst.threshold_snapshot.org_id`` and
  ``banking.bank_transaction.org_id`` to ``ON DELETE RESTRICT`` in
  the DDL, but the Django mirrors kept ``on_delete=models.CASCADE``
  (``threshold_snapshot.py:81``; ``BankTransaction`` via the shared
  ``TenantModel`` base's CASCADE). Django's deletion collector
  deletes the children BEFORE the org delete reaches the DB, so the
  database restriction never fires on the ORM path — r1's dynamic
  proof: a threshold-only org deleted via ``Organisation.delete()``
  returned both rows gone.
- ``journal.entry`` carries the same RESTRICT in the DDL and
  ``on_delete=CASCADE`` on ``JournalEntry.org`` — the same class.
- the P282 precedent already exists in the tree:
  ``retained_asset`` / ``settlement_allocation`` / ``gst_return`` /
  ``invoice_document`` all carry ``on_delete=models.PROTECT`` (the
  "ORM RESTRICT mirror" convention).

The fix (docs/REMEDIATION_PLAN_2026-12-27_P318.md §1 B): the three
misaligned mirrors move to ``PROTECT`` (r1's demanded direct ORM
negative tests land with them).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.db.models.deletion import ProtectedError
from django.utils import timezone

from apps.core.models import (
    BankTransaction,
    Organisation,
    ThresholdSnapshot,
)

if TYPE_CHECKING:
    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


def _bare_org(label: str) -> Organisation:
    """The conftest-factory shape (the honest required fields)."""
    import uuid as uuid_module

    from tests.conftest import unique_uen

    return Organisation.objects.create(
        id=uuid_module.uuid4(),
        name=label,
        legal_name=f"{label} Pte Ltd",
        uen=unique_uen(),
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
        address_line_1="1 Raffles Place",
        city="Singapore",
        country="SG",
    )


def _threshold_only_org(user: AppUser) -> tuple[Organisation, ThresholdSnapshot]:
    """An org whose ONLY dependent row is a threshold snapshot —
    r1's own isolation shape (no incidental account protection)."""
    from apps.core.models import ThresholdSnapshot

    org = _bare_org("P318 Threshold-Only Org")
    snapshot = ThresholdSnapshot.objects.create(
        org=org,
        snapshot_date=date(2026, 1, 31),
        rolling_12m_revenue=Decimal("50000.0000"),
        threshold_amount=Decimal("1000000.0000"),
        threshold_pct=Decimal("5.0000"),
        statutory_cy_revenue=Decimal("30000.0000"),
        alert_level="NONE",
    )
    return org, snapshot


def _bank_only_org(user: AppUser) -> tuple[Organisation, BankTransaction]:
    """An org whose ONLY dependent row is a bank transaction feed row
    (the imported bank-feed evidence the v1.2.103 rung protects)."""

    org = _bare_org("P318 Bank-Only Org")
    from apps.core.models import Account, BankAccount, BankTransaction

    gl_account = Account.objects.create(
        org=org, code="1060", name="P318 bank GL", account_type="ASSET"
    )
    account = BankAccount.objects.create(
        org=org,
        account_name="P318 feed account",
        bank_name="P318 Bank",
        account_number="P318-ACCT",
        currency="SGD",
        gl_account=gl_account,
    )
    txn = BankTransaction.objects.create(
        org=org,
        bank_account=account,
        transaction_date=date(2026, 12, 1),
        amount=Decimal("50.0000"),
        description="P318 bank-feed evidence row",
    )
    return org, txn


class TestOrmRetentionP318:
    def test_b1_threshold_snapshot_is_protected_at_the_orm(
        self, test_user: AppUser
    ) -> None:
        """THE headline defect (r1's dynamic proof): the threshold-only
        org's ORM delete REFUSES (ProtectedError) — the statutory
        turnover evidence survives the application's own delete path.
        RED on the pre-P318 tree: the CASCADE mirror deleted both
        rows silently."""
        org, snapshot = _threshold_only_org(test_user)
        with pytest.raises(ProtectedError):
            org.delete()
        assert Organisation.objects.filter(id=org.id).exists(), (
            "the org row survives the refused delete"
        )
        snapshot.refresh_from_db()
        assert snapshot.pk is not None, (
            "the statutory turnover evidence (the ADR-P182 record) "
            "survives — never silently deleted through the ORM"
        )

    def test_b2_bank_transaction_is_protected_at_the_orm(
        self, test_user: AppUser
    ) -> None:
        """The v1.2.103 rung's twin: the bank-feed evidence row's org
        refuses the ORM delete (the imported statement evidence)."""
        org, txn = _bank_only_org(test_user)
        with pytest.raises(ProtectedError):
            org.delete()
        assert Organisation.objects.filter(id=org.id).exists()
        txn.refresh_from_db()
        assert txn.pk is not None, (
            "the imported bank-feed evidence survives the refused delete"
        )

    def test_b3_journal_entry_is_protected_at_the_orm(
        self, test_user: AppUser
    ) -> None:
        """The journal family's own mirror: an org holding ANY journal
        entry refuses the ORM delete (the DDL's RESTRICT — the ledger
        is statutory evidence; the CASCADE mirror bypassed it)."""
        from apps.core.models import (
            Account,
            FiscalPeriod,
            FiscalYear,
            JournalEntry,
            JournalLine,
        )

        org = _bare_org("P318 Journal-Only Org")
        fy = FiscalYear.objects.create(
            org=org, label="FY2026", start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31), is_closed=False,
        )
        period = FiscalPeriod.objects.create(
            org=org, fiscal_year=fy, label="2026-01", period_number=1,
            start_date=date(2026, 1, 1), end_date=date(2026, 1, 31),
            is_open=True,
        )
        account = Account.objects.create(
            org=org, code="9999", name="P318 probe", account_type="ASSET"
        )
        entry = JournalEntry.objects.create(
            org=org, fiscal_year=fy, fiscal_period=period,
            entry_number=91001, entry_date=date(2026, 1, 15),
            source_type="MANUAL", narration="P318 retention probe",
            posted_by=test_user, posted_at=timezone.now(),
        )
        JournalLine.objects.create(
            org=org, entry=entry, line_number=1, account=account,
            description="probe", debit=Decimal("1.00"), credit=Decimal("0.00"),
            base_debit=Decimal("1.00"), base_credit=Decimal("0.00"),
        )
        JournalLine.objects.create(
            org=org, entry=entry, line_number=2, account=account,
            description="probe (balancing CR)", debit=Decimal("0.00"),
            credit=Decimal("1.00"),
            base_debit=Decimal("0.00"), base_credit=Decimal("1.00"),
        )
        with pytest.raises(ProtectedError):
            org.delete()
        assert JournalEntry.objects.filter(id=entry.id).exists(), (
            "the journal entry (statutory evidence) survives"
        )

    def test_b4_the_clean_org_still_deletes(
        self, test_user: AppUser
    ) -> None:
        """The control: an org with NO protected rows deletes cleanly
        (the PROTECT mirrors never over-block the bare lifecycle)."""
        org = _bare_org("P318 Clean Org")
        deleted, _rows = org.delete()
        assert deleted is not None and deleted >= 1
        assert not Organisation.objects.filter(id=org.id).exists()
