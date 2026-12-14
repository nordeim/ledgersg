"""P208 (audit 2026-12-13 report 2: R9-M1's remaining half) — the
manual-line control-account guard.

R9-M1's measured truth (the audit's live evidence): a MANUAL entry
dated 2026-05-15, ``DR 1010 / CR 2600 GST Output Tax 10.00`` returned
201 — the GL GST liability moved without a Box 6 movement (the silent
GL-to-F5 reconciliation break); the AR/AP class is the same defect
(a manual AR bump diverges the subledger from the GL). The schema's
own doctrine — the ``coa.account.is_control`` column comment — has
said it all along: "Control accounts (AR, AP) receive postings only
from sub-ledger documents, not manual journals." The API never
enforced it.

The P206 wave closed the OTHER half (the ``source_type`` forge — the
create surface is MANUAL-only). This leg closes the account-class
half: ``JournalService.create_entry`` refuses a MANUAL entry whose
lines land on ``is_system=TRUE OR is_control=TRUE`` accounts — the
typed ``system_control_account`` naming the offending account's code
+ name, the class (AR/AP/GST — subledger- and system-managed), and
the sanctioned paths (the document posting services; the REVERSAL
flow). The REVERSAL source_type stays exempt (the sanctioned
correction path — the §11c trigger verifies pairs), and every system
word (SALES_INVOICE &c.) posts 1200/2600 by design.

This suite pins:

1. the audit's exact repro — ``DR 6100 / CR 2600`` MANUAL refuses
   with the typed ``system_control_account``;
2. the AR control refusal — ``DR 1200 / CR 4000`` MANUAL refuses
   (the subledger-managed class);
3. the non-system pass-through — a MANUAL ``DR 6100 / CR 4000``
   still posts (the ordinary adjusting entry);
4. the REVERSAL exemption — a REVERSAL entry whose lines land on a
   system account still posts (the sanctioned correction path);
5. the error message shape — the offending code + name + the
   sanctioned-path remedy;
6. the API surface — the create endpoint's typed refusal.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from apps.journal.services import JournalService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation

pytestmark = pytest.mark.django_db


def _lines(*pairs: Any) -> list[dict[str, Any]]:
    """[(account, debit, credit), ...] -> the create_entry line dicts."""
    return [
        {
            "account_id": str(account.id),
            "description": f"line {account.code}",
            "debit": str(debit),
            "credit": str(credit),
        }
        for account, debit, credit in pairs
    ]


def _create(
    org: Any,
    period: Any,
    user: Any,
    accounts: dict[str, Any],
    *,
    source_type: str = "MANUAL",
    pairs: list[Any] | None = None,
) -> Any:
    if pairs is None:
        pairs = [
            (accounts["6100"], Decimal("100.00"), Decimal("0")),
            (accounts["4000"], Decimal("0"), Decimal("100.00")),
        ]
    return JournalService.create_entry(
        org_id=org.id,
        entry_date=date(2024, 1, 15),
        source_type=source_type,
        narration=f"P208 {source_type}",
        lines=_lines(*pairs),
        fiscal_period_id=period.id,
        user_id=user.id,
    )


# ---------------------------------------------------------------------------
# the guard
# ---------------------------------------------------------------------------


class TestControlAccountGuardP208:
    def test_the_audit_repro_cr_2600_refuses(
        self, test_organisation: Organisation,
        test_fiscal_period: FiscalPeriod, test_user: AppUser,
        test_accounts: dict[str, Account],
    ) -> None:
        """Row 1 (the audit's exact repro): a MANUAL entry crediting
        2600 GST Output Tax refuses — the GL GST liability cannot move
        without a Box 6 movement (the silent reconciliation break)."""
        with pytest.raises(ValidationError) as excinfo:
            _create(
                test_organisation,
                test_fiscal_period,
                test_user,
                test_accounts,
                pairs=[
                    (test_accounts["6100"], Decimal("10.00"), Decimal("0")),
                    (test_accounts["2600"], Decimal("0"), Decimal("10.00")),
                ],
            )
        assert excinfo.value.code == "system_control_account"

    def test_the_ar_control_refuses(
        self, test_organisation: Organisation,
        test_fiscal_period: FiscalPeriod, test_user: AppUser,
        test_accounts: dict[str, Account],
    ) -> None:
        """Row 2 (the subledger class): a MANUAL debit to 1200 AR
        refuses — the AR control account receives postings only from
        sub-ledger documents (the schema's own comment)."""
        with pytest.raises(ValidationError) as excinfo:
            _create(
                test_organisation,
                test_fiscal_period,
                test_user,
                test_accounts,
                pairs=[
                    (test_accounts["1200"], Decimal("100.00"), Decimal("0")),
                    (test_accounts["4000"], Decimal("0"), Decimal("100.00")),
                ],
            )
        assert excinfo.value.code == "system_control_account"

    def test_the_ordinary_adjusting_entry_still_posts(
        self, test_organisation: Organisation,
        test_fiscal_period: FiscalPeriod, test_user: AppUser,
        test_accounts: dict[str, Account],
    ) -> None:
        """Row 3 (the zero-regression control): a MANUAL
        ``DR 6100 / CR 4000`` entry posts — the ordinary adjusting
        entry class is untouched."""
        entry = _create(
            test_organisation, test_fiscal_period, test_user, test_accounts
        )
        assert entry.source_type == "MANUAL"
        assert entry.lines.count() == 2

    def test_the_reversal_path_is_exempt(
        self, test_organisation: Organisation,
        test_fiscal_period: FiscalPeriod, test_user: AppUser,
        test_accounts: dict[str, Account],
    ) -> None:
        """Row 4 (the sanctioned correction path): a REVERSAL entry
        whose lines land on a system account still posts (the §11c
        trigger verifies the pair — the correction flow never refuses)."""
        entry = _create(
            test_organisation,
            test_fiscal_period,
            test_user,
            test_accounts,
            source_type="REVERSAL",
            pairs=[
                (test_accounts["2600"], Decimal("10.00"), Decimal("0")),
                (test_accounts["4000"], Decimal("0"), Decimal("10.00")),
            ],
        )
        assert entry.source_type == "REVERSAL"

    def test_the_error_names_the_account_and_the_class(
        self, test_organisation: Organisation,
        test_fiscal_period: FiscalPeriod, test_user: AppUser,
        test_accounts: dict[str, Account],
    ) -> None:
        """Row 5 (the message shape): the refusal names the offending
        account's code + name and the sanctioned-path remedy."""
        with pytest.raises(ValidationError) as excinfo:
            _create(
                test_organisation,
                test_fiscal_period,
                test_user,
                test_accounts,
                pairs=[
                    (test_accounts["1200"], Decimal("100.00"), Decimal("0")),
                    (test_accounts["4000"], Decimal("0"), Decimal("100.00")),
                ],
            )
        message = excinfo.value.message
        assert "1200" in message
        assert "Accounts Receivable" in message


# ---------------------------------------------------------------------------
# the API surface
# ---------------------------------------------------------------------------


class TestControlAccountApiSurfaceP208:
    def test_the_create_endpoint_refuses_the_control_line(
        self, api_client: Any, test_organisation: Organisation,
        test_fiscal_period: FiscalPeriod, test_user: AppUser,
        test_accounts: dict[str, Account],
    ) -> None:
        """Row 6 (the API surface): the journal create endpoint answers
        the typed 400 (the service refusal surfaces through the
        standard envelope)."""
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(test_user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}"
        )

        response = api_client.post(
            f"/api/v1/{test_organisation.id}/journal-entries/entries/",
            {
                "entry_date": "2024-01-15",
                "source_type": "MANUAL",
                "narration": "P208 API repro",
                "fiscal_period_id": str(test_fiscal_period.id),
                "lines": [
                    {
                        "account_id": str(test_accounts["1200"].id),
                        "description": "AR bump",
                        "debit": "100.00",
                        "credit": "0.00",
                    },
                    {
                        "account_id": str(test_accounts["4000"].id),
                        "description": "revenue",
                        "debit": "0.00",
                        "credit": "100.00",
                    },
                ],
            },
            format="json",
        )
        assert response.status_code == 400, response.data
        assert "1200" in str(response.data), (
            "the typed refusal surfaces through the API envelope"
        )
