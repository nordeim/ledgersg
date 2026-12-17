"""P236 / Leg A — the reporting base-currency basis gate (V1).

The 2026-12-17 audit reports' FX finding (report 1's LSG11-M01,
report 4's LSG15-M04), validated at source this session: the P&L,
the Balance Sheet and ``JournalService.get_account_balance``
aggregate the TRANSACTION-currency columns (``debit``/``credit``)
while labelling the result in the org's BASE currency — the P98/M-04
base-column convention (already live in ``get_trial_balance``) never
reached these four surfaces.

The probe: a USD entry at rate 1.35 (transaction 100.00 / base
135.00) — every surface must answer the SGD base figures (135.00),
never the transaction figures (100.00). The SGD control row proves
the byte-identical back-compat (rate 1 ⇒ base == transaction per
line, the whole existing SGD corpus).

The gates: t1 (RED on the unfixed tree — the four surfaces answer
100.00) + t1c (the SGD control, GREEN by construction).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from apps.core.models import Account, AccountType
from apps.journal.services.journal_service import JournalService

if TYPE_CHECKING:
    from uuid import UUID

    from apps.core.models import (
        AppUser,
        FiscalPeriod,
        JournalEntry,
        Organisation,
)


def _link_type_ref(account_code: str, type_code: str, org_id: UUID) -> None:
    """Link the fixture account to the seeded coa.account_type row —
    the P&L/BS filters ride account_type_ref__code (the P8 contract);
    the conftest fixture accounts carry the varchar only."""
    from apps.core.models import Account

    ref = AccountType.objects.get(code=type_code)
    Account.objects.filter(org_id=org_id, code=account_code).update(
        account_type_ref=ref
    )


@pytest.fixture
def fx_entry(
    test_user: AppUser,
    test_organisation: Organisation,
    test_accounts: dict[str, Account],
    test_fiscal_period: FiscalPeriod,
) -> JournalEntry:
    """A posted USD journal entry at rate 1.35: 100.00 USD debit AR /
    100.00 USD credit revenue — base 135.00 / 135.00."""
    _link_type_ref("1410", "ASSET", test_organisation.id)
    _link_type_ref("4000", "REVENUE", test_organisation.id)
    return JournalService.create_entry(
        org_id=test_organisation.id,
        entry_date=date(2024, 1, 20),
        source_type="MANUAL",
        narration="FX entry (P236 t1)",
        lines=[
            {
                "account_id": test_accounts["1410"].id,
                "debit": Decimal("100.00"),
                "credit": Decimal("0.00"),
                "currency": "USD",
                "exchange_rate": Decimal("1.350000"),
                "description": "AR (USD)",
            },
            {
                "account_id": test_accounts["4000"].id,
                "debit": Decimal("0.00"),
                "credit": Decimal("100.00"),
                "currency": "USD",
                "exchange_rate": Decimal("1.350000"),
                "description": "Revenue (USD)",
            },
        ],
        user_id=test_user.id,
    )


class TestReportingBaseBasisP236:
    """t1: the FX row — every reporting surface answers the BASE figures."""

    @pytest.mark.django_db
    def test_t1_get_account_balance_answers_base_figures(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        fx_entry: JournalEntry,
    ) -> None:
        balance = JournalService.get_account_balance(
            org_id=test_organisation.id, account_id=test_accounts["1410"].id
        )
        assert balance == Decimal("135.00"), (
            "get_account_balance must aggregate the BASE-currency columns "
            f"(expected 135.00 SGD at rate 1.35; got {balance} — the "
            "transaction-currency aggregate)"
        )

    @pytest.mark.django_db
    def test_t1_profit_loss_answers_base_figures(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        fx_entry: JournalEntry,
    ) -> None:
        from apps.reporting.views import FinancialReportView

        response = FinancialReportView()._get_profit_loss(
            test_organisation.id,
            date(2024, 1, 1),
            date(2024, 12, 31),
            "SGD",
        )
        data: dict[str, Any] = response.data["data"]
        revenue_total = Decimal(data["revenue_total"])
        assert revenue_total == Decimal("135.00"), (
            "the P&L revenue total must be the BASE-currency aggregate "
            f"(expected 135.00 SGD; got {revenue_total} — the "
            "transaction-currency aggregate mislabelled as SGD)"
        )
        lines = data["sections"]["revenue"]
        assert lines, "the FX revenue line must appear on the P&L"
        assert Decimal(lines[0]["amount"]) == Decimal("135.00"), (
            "the P&L per-account line must carry the BASE figure"
        )

    @pytest.mark.django_db
    def test_t1_balance_sheet_answers_base_figures(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        fx_entry: JournalEntry,
    ) -> None:
        from apps.reporting.views import FinancialReportView

        response = FinancialReportView()._get_balance_sheet(
            test_organisation.id, date(2024, 12, 31), "SGD"
        )
        data: dict[str, Any] = response.data["data"]
        assets_total = Decimal(data["assets_total"])
        assert assets_total == Decimal("135.00"), (
            "the Balance Sheet asset total must be the BASE-currency "
            f"aggregate (expected 135.00 SGD; got {assets_total})"
        )
        asset_lines = data["sections"]["assets"]
        assert asset_lines, "the FX asset line must appear on the Balance Sheet"
        assert Decimal(asset_lines[0]["amount"]) == Decimal("135.00"), (
            "the Balance Sheet per-account line must carry the BASE figure"
        )

    @pytest.mark.django_db
    def test_t1c_sgd_control_byte_identical(
        self,
        test_user: AppUser,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """t1c — the SGD control: the existing SGD corpus' figures stay
        byte-identical (rate 1 ⇒ base == transaction per line)."""
        _link_type_ref("1410", "ASSET", test_organisation.id)
        _link_type_ref("4000", "REVENUE", test_organisation.id)
        entry = JournalService.create_entry(
            org_id=test_organisation.id,
            entry_date=date(2024, 1, 20),
            source_type="MANUAL",
            narration="SGD control (P236 t1c)",
            lines=[
                {
                    "account_id": test_accounts["1410"].id,
                    "debit": Decimal("100.00"),
                    "credit": Decimal("0.00"),
                    "description": "AR",
                },
                {
                    "account_id": test_accounts["4000"].id,
                    "debit": Decimal("0.00"),
                    "credit": Decimal("100.00"),
                    "description": "Revenue",
                },
            ],
            user_id=test_user.id,
        )
        assert entry is not None

        balance = JournalService.get_account_balance(
            org_id=test_organisation.id, account_id=test_accounts["1410"].id
        )
        assert balance == Decimal("100.00")

        from apps.reporting.views import FinancialReportView

        pl = FinancialReportView()._get_profit_loss(
            test_organisation.id, date(2024, 1, 1), date(2024, 12, 31), "SGD"
        )
        pl_data: dict[str, Any] = pl.data["data"]
        assert Decimal(pl_data["revenue_total"]) == Decimal("100.00")
