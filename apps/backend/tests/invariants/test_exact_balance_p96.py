"""P96 — the exact journal balance + the 6990 rounding line (audit A17).

``journal.validate_balance`` tolerates ``v_diff > 0.0001`` — the audit's
probe P7 committed a 100.0001/100.0000 entry. The tolerance exists
because ``create_entry`` rounds EVERY line's base at 4 dp
(``money(debit * line_rate)``) while the AR/AP line carries
``money(total_incl * rate)`` — the per-line rounding residue can reach
n x 0.00005 and EXCEED the tolerance on multi-line FX postings (the
audit's simulation: max 0.0003 > 0.0001 -> commit REJECTED).

The fix (T2): the schema's trigger goes EXACT (``v_diff <> 0`` raises),
and ``create_entry`` posts the residue as an explicit FX rounding line to
the seeded **6990 Rounding Difference** account (posted in the base
currency at rate 1) — the tolerance's job is done by a real, visible,
auditable line instead of a silent fudge.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.journal.services import JournalService
from common.decimal_utils import money

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation


def _fx_residue_entry(org, accounts, user, period, rate: Decimal, debit_copies: int = 2):
    """The A17 repro shape: doc-currency balanced (n x 0.5000 debit =
    n x 0.5000 credit), but the per-line base rounding diverges.

    money() rounds HALF_EVEN at 4 dp, so the residue construction must
    force a 5th-decimal 6: at rate 1.00012 each 0.5000 debit line books
    money(0.50006) = 0.5001 (rounds UP), while the single aggregated
    credit money(n x 0.5000 x 1.00012) rounds up only ONCE — 2 copies:
    sum(base_debit) = 1.0002 vs credit 1.0001 (a 0.0001 residue: inside
    the OLD tolerance — the silently-absorbed class); 4 copies: 2.0004
    vs 2.0002 (a 0.0002 residue: ABOVE the old 0.0001 tolerance — the
    class the old trigger REJECTED at commit).
    """
    lines = [
        {
            "account_id": accounts["1200"].id,
            "debit": Decimal("0.5000"),
            "credit": Decimal("0"),
            "currency": "USD",
            "exchange_rate": rate,
        }
        for _ in range(debit_copies)
    ]
    lines.append(
        {
            "account_id": accounts["4000"].id,
            "debit": Decimal("0"),
            "credit": Decimal("0.5000") * debit_copies,
            "currency": "USD",
            "exchange_rate": rate,
        }
    )
    return {
        "org_id": org.id,
        "entry_date": date(2024, 1, 15),
        "source_type": "MANUAL",
        "narration": "the A17 FX residue",
        "fiscal_period_id": period.id,
        "user_id": user.id,
        "lines": lines,
    }


class TestExactBalance:
    @pytest.mark.django_db
    def test_the_fx_residue_commits_with_a_rounding_line(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The headline: the multi-line FX entry COMMITS and balances
        EXACTLY in base currency — the residue lands on 6990 as a real
        line, not inside a tolerance."""
        payload = _fx_residue_entry(
            test_organisation,
            test_accounts,
            test_user,
            test_fiscal_period,
            rate=Decimal("1.00012"),
        )
        entry = JournalService.create_entry(**payload)

        base_debits = sum(
            (line.base_debit or Decimal("0") for line in entry.lines.all()),
            Decimal("0"),
        )
        base_credits = sum(
            (line.base_credit or Decimal("0") for line in entry.lines.all()),
            Decimal("0"),
        )
        assert base_debits == base_credits, (
            f"the entry must balance EXACTLY in base currency — got "
            f"debits {base_debits} vs credits {base_credits} (the residue "
            f"must be absorbed by the rounding line, not a tolerance)"
        )

        rounding_lines = entry.lines.filter(account__code="6990")
        assert rounding_lines.count() == 1, (
            "the FX residue must post as ONE explicit line on 6990 "
            "Rounding Difference (the seeded account)"
        )
        # the expected residue, computed with the same money() the
        # journal uses: 2 x money(0.5000*1.00012) - money(1.0000*1.00012)
        expected_residue = money(Decimal("0.5000") * Decimal("1.00012")) * 2 - money(
            Decimal("1.0000") * Decimal("1.00012")
        )
        line = rounding_lines.first()
        assert (line.base_credit - line.base_debit) == expected_residue, (
            f"the rounding line must carry the computed residue "
            f"{expected_residue} — got {line.base_credit - line.base_debit}"
        )

    @pytest.mark.django_db
    def test_the_tolerance_case_now_commits(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The class the OLD trigger rejected: 4 x 0.5000 debit at
        1.00012 leaves a 0.0002 residue — ABOVE the pre-v1.2.7 0.0001
        tolerance, so the old entry FAILED at commit (the audit's own
        simulation class). With the rounding line it commits and
        balances exactly."""
        payload = _fx_residue_entry(
            test_organisation,
            test_accounts,
            test_user,
            test_fiscal_period,
            rate=Decimal("1.00012"),
            debit_copies=4,
        )
        entry = JournalService.create_entry(**payload)
        base_debits = sum(
            (line.base_debit or Decimal("0") for line in entry.lines.all()),
            Decimal("0"),
        )
        base_credits = sum(
            (line.base_credit or Decimal("0") for line in entry.lines.all()),
            Decimal("0"),
        )
        assert base_debits == base_credits

    @pytest.mark.django_db
    def test_a_deliberately_unbalanced_entry_is_rejected(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The audit's probe P7: debit 100.0001 / credit 100.0000 at
        rate 1 — a REAL imbalance the old tolerance waved through (and
        the exact contract must reject at either the typed pre-check or
        the DB trigger — never commit)."""
        with pytest.raises(Exception, match="(?i)must equal|[Uu]nbalanced"):
            JournalService.create_entry(
                org_id=test_organisation.id,
                entry_date=date(2024, 1, 15),
                source_type="MANUAL",
                narration="the P7 unbalanced entry",
                fiscal_period_id=test_fiscal_period.id,
                user_id=test_user.id,
                lines=[
                    {
                        "account_id": test_accounts["1200"].id,
                        "debit": Decimal("100.0001"),
                        "credit": Decimal("0"),
                    },
                    {
                        "account_id": test_accounts["4000"].id,
                        "debit": Decimal("0"),
                        "credit": Decimal("100.0000"),
                    },
                ],
            )

    @pytest.mark.django_db
    def test_a_balanced_sgd_entry_adds_no_rounding_line(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The guard: SGD entries (rate 1, exact money) never grow a
        rounding line — the seam must stay silent when there is no
        residue."""
        entry = JournalService.create_entry(
            org_id=test_organisation.id,
            entry_date=date(2024, 1, 15),
            source_type="MANUAL",
            narration="the plain SGD entry",
            fiscal_period_id=test_fiscal_period.id,
            user_id=test_user.id,
            lines=[
                {
                    "account_id": test_accounts["1200"].id,
                    "debit": Decimal("100.00"),
                    "credit": Decimal("0"),
                },
                {
                    "account_id": test_accounts["4000"].id,
                    "debit": Decimal("0"),
                    "credit": Decimal("100.00"),
                },
            ],
        )
        assert entry.lines.filter(account__code="6990").count() == 0
