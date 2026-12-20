"""P256 TDD module (Wave E) — the account-unlock critical audit
(the audits' M03 family: LSG19-M03, LSG20-M03, LSG21-M04, LSG22-M08)
+ the settlement cash-truth arm (the M04/FIN-01/H5 family).

e1-e3: ``_emit_account_audit(..., critical=True)`` accepts the flag,
never passes it to ``AuditEventLog.emit``, and the except swallows
every failure — the unlock path's audit is fail-open (the audits'
named remedy: propagate + re-raise when critical, matching
``_emit_mfa_audit``).

f1-f3: ``get_settlement_position`` counts the ALLOCATION amounts
(not the evidence amounts) toward CASH_RECONCILED — a S$1 payment on
a S$50 allocation counts 50; and a no-evidence OUTSTANDING return
reads DECLARED_SETTLED instead of the honest UNPAID.
"""

from __future__ import annotations

import uuid as uuid_mod
from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone

pytestmark = pytest.mark.django_db

FIVE = Decimal("5.00")


class TestAccountAuditCriticalP256:
    def test_e1_the_flag_reaches_the_emitter(self, test_user: Any) -> None:
        from unittest.mock import patch

        from apps.core.services.auth_service import _emit_account_audit

        with patch("apps.core.models.AuditEventLog.emit") as emit:
            _emit_account_audit(test_user, "ACCOUNT_UNLOCKED", critical=True)
        assert emit.call_count == 1
        assert emit.call_args.kwargs.get("critical") is True, (
            "P256 e1 RED: the critical flag never reaches "
            "AuditEventLog.emit (the audits' inert-parameter finding)."
        )

    def test_e2_the_critical_failure_raises(self, test_user: Any) -> None:
        from unittest.mock import patch

        from apps.core.services.auth_service import (
            _emit_account_audit,
        )

        with patch(
            "apps.core.models.AuditEventLog.emit",
            side_effect=RuntimeError("emit down"),
        ):
            try:
                _emit_account_audit(test_user, "ACCOUNT_UNLOCKED", critical=True)
            except RuntimeError:
                pass  # the expected re-raise
            else:
                raise AssertionError(
                    "P256 e2 RED: a critical=True emission failure must "
                    "RE-RAISE (the unlock must not succeed silently "
                    "without its audit row — the audits' fail-open "
                    "finding)."
                )

    def test_e3_the_non_critical_stays_fail_open(self, test_user: Any) -> None:
        from unittest.mock import patch

        from apps.core.services.auth_service import _emit_account_audit

        with patch(
            "apps.core.models.AuditEventLog.emit",
            side_effect=RuntimeError("emit down"),
        ):
            _emit_account_audit(test_user, "LOGIN")  # must not raise


def _filed_return(org: Any, box8: Decimal) -> Any:
    from apps.core.models import GSTReturn

    period_end = timezone.localdate().replace(day=1) - timedelta(days=1)
    # P274 (the fresh-environment audit's date-fragility find): the
    # pre-P274 `today - 20 days` lands on a MONTH'S DAY 1 when the
    # Asia/Singapore civil date has rolled past midnight (the sandbox
    # runs UTC) — period_end.replace(day=1) == period_end then, and
    # chk_return_dates (period_end > period_start) refuses the row.
    # The previous month's LAST day is always a valid statutory
    # period end on any calendar day.
    if box8 >= 0:
        box6, box7 = box8 + Decimal("1.00"), Decimal("1.00")
    else:
        box6, box7 = Decimal("0.00"), Decimal("1.00") + -box8
    return GSTReturn.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        return_type="F5",
        period_start=period_end.replace(day=1),
        period_end=period_end,
        status="FILED",
        filing_due_date=period_end + timedelta(days=30),
        filed_at=timezone.now(),
        box6_output_tax=box6,
        box7_input_tax_claimable=box7,
        box8_net_gst=box8,
    )


def _payment(org: Any, amount: Decimal) -> Any:
    from apps.core.models import Account, BankAccount, Contact, Payment

    contact = Contact.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        contact_type="SUPPLIER",
        name=f"IRAS {uuid_mod.uuid4().hex[:6]}",
    )
    gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
        name=f"Bank GL {uuid_mod.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    account = BankAccount.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        account_name=f"Ops {uuid_mod.uuid4().hex[:6]}",
        bank_name="DBS",
        account_number=uuid_mod.uuid4().hex[:10].upper(),
        currency="SGD",
        gl_account=gl,
    )
    return Payment.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        # P263: the direction-honest fixture — a PAYMENT (money
        # TO IRAS) allocation's evidence is a MADE payment; the
        # pre-P263 RECEIVED fixture was the wrong-direction shape
        payment_type="MADE",
        payment_number=f"PAY-{uuid_mod.uuid4().hex[:8].upper()}",
        payment_date=timezone.localdate(),
        currency="SGD",
        amount=amount,
        base_amount=amount,
        contact=contact,
        bank_account=account,
    )


class TestSettlementCashTruthP256:
    def test_f1_the_shortfall_is_not_reconciled(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """A S$1 payment linked to a S$5 liability: the pre-fix
        position counts the ALLOCATION amount and reads
        CASH_RECONCILED — the honest read is a shortfall (the
        audits' S$1-on-S$50 exhibit)."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, FIVE)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=FIVE,
            payment_date=timezone.localdate(),
            payment_reference="f1 probe",
            idempotency_key="p256-f1-" + uuid_mod.uuid4().hex[:10],
        )
        pay = _payment(test_organisation, Decimal("1.00"))
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            return_id=ret.id,
            allocation_id=alloc.id,
            payment_id=pay.id,
        )
        position = GSTReturnService.get_settlement_position(
            org_id=test_organisation.id, return_id=ret.id
        )
        assert position["cash_state"] != "CASH_RECONCILED", (
            "P256 f1 RED: a S$1 payment on a S$5 liability must NOT "
            f"read CASH_RECONCILED (the declared-amount truth); got "
            f"{position.get('cash_state')}"
        )
        assert position.get("cash_shortfall") == Decimal("4.00"), (
            f"the honest shortfall figure must surface (got {position.get('cash_shortfall')})"
        )

    def test_f2_the_unpaid_outstanding_is_not_declared_settled(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, FIVE)
        GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=FIVE,
            payment_date=timezone.localdate(),
            payment_reference="f2 probe",
            idempotency_key="p256-f2-" + uuid_mod.uuid4().hex[:10],
        )
        position = GSTReturnService.get_settlement_position(
            org_id=test_organisation.id, return_id=ret.id
        )
        assert position["cash_state"] == "UNPAID", (
            "P256 f2 RED: a filed return with NO cash evidence must "
            f"read UNPAID, never DECLARED_SETTLED; got "
            f"{position.get('cash_state')}"
        )
