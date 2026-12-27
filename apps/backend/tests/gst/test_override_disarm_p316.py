"""P316/Wave A — the C1/C2/C3 register: the §11e override pair's DB-layer
arm and its disarm. The P315 comment claimed "The GUC reverts with the
savepoint" — false on the success/no-apportionment lanes (set_config's
third arg true is SET LOCAL: lasts to the END of the transaction; RELEASE
SAVEPOINT does not cancel it), so the pair stayed armed for the rest of
the request transaction — a latent bypass. The fix disarms the pair
explicitly at the with-block end, and this family proves BOTH arms at the
DB layer directly (the filing gate makes the "today inside a filed
window" class unreachable, so the honest proof is the DB trigger's own
behavior under the armed/disarmed pair — the P131 family's own
shell-grade writer lane).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.db import connection, transaction
from django.utils import timezone

from apps.core.models import (
    FiscalPeriod,
    FiscalYear,
    GSTReturn,
    JournalEntry,
    JournalLine,
    Organisation,
)
from apps.gst.services import GSTReturnService

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser


def _locked_period_return(org: Organisation) -> GSTReturn:
    """A FILED return covering 2024-01 (the past-period window) — the DB
    trigger's lock target."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="FILED",
    )


def _fy_and_period(org: Organisation) -> FiscalPeriod:
    """The 2024-01 fiscal substrate the shell writer needs."""
    fy = FiscalYear.objects.create(
        org=org,
        label="FY2024",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        is_closed=False,
    )
    return FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="2024-01",
        period_number=1,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31),
        is_open=True,
    )


def _direct_entry(
    org: Organisation,
    the_date: date,
    account: Account,
    poster: AppUser,
    entry_number: int = 1,
) -> JournalEntry:
    """The P131 family's shell-grade writer: direct ORM, bypassing every
    service guard — the DB trigger's own arm is what's probed."""
    fy = FiscalYear.objects.filter(
        org=org, start_date__lte=the_date, end_date__gte=the_date
    ).first()
    period = FiscalPeriod.objects.filter(
        org=org,
        start_date__lte=the_date,
        end_date__gte=the_date,
    ).first()
    if fy is None or period is None:
        period = _fy_and_period(org)
        fy = period.fiscal_year
    entry = JournalEntry.objects.create(
        org=org,
        fiscal_year=fy,
        fiscal_period=period,
        entry_number=entry_number,
        entry_date=the_date,
        source_type="MANUAL",
        narration="P316 C1 probe",
        posted_by=poster,
        posted_at=timezone.now(),
    )
    JournalLine.objects.create(
        org=org,
        entry=entry,
        line_number=1,
        account=account,
        description="P316 C1 probe line (DR)",
        debit=Decimal("100.00"),
        credit=Decimal("0.00"),
        base_debit=Decimal("100.00"),
        base_credit=Decimal("0.00"),
    )
    JournalLine.objects.create(
        org=org,
        entry=entry,
        line_number=2,
        account=account,
        description="P316 C1 probe line (CR)",
        debit=Decimal("0.00"),
        credit=Decimal("100.00"),
        base_debit=Decimal("0.00"),
        base_credit=Decimal("100.00"),
    )
    return entry


def _arm(ticket: str) -> None:
    with connection.cursor() as c:
        c.execute(
            "SELECT set_config("
            "'ledgersg.period_lock_override', 'on', true)"
        )
        c.execute(
            "SELECT set_config("
            "'ledgersg.period_lock_override_ticket', %s, true)",
            [ticket],
        )


def _disarm() -> None:
    """The C1 fix's own shape: the seam's end-of-block disarm."""
    with connection.cursor() as c:
        c.execute(
            "SELECT set_config("
            "'ledgersg.period_lock_override', 'off', true)"
        )
        c.execute(
            "SELECT set_config("
            "'ledgersg.period_lock_override_ticket', '', true)"
        )


@pytest.mark.django_db
class TestTheOverridePairDisarmP316:
    def test_c1_the_pair_arms_and_disarms_at_the_db_layer(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The C1 core, proven at the DB trigger's own arm: with the
        pair ARMED, an entry INSERT dated inside the FILED window is
        CARRIED by the trigger (the override's documented purpose);
        with the pair DISARMED (the seam's new end-of-block state), the
        same INSERT is REFUSED by core.enforce_gst_period_lock. The
        disarm is load-bearing — the pair never outlives the seam."""
        org = test_organisation
        _locked_period_return(org)

        # ARMED: the DB trigger's override lane carries the INSERT
        with transaction.atomic():
            _arm("p316-armed-probe")
            entry = _direct_entry(
                org,
                date(2024, 1, 15),
                test_accounts["1600"],
                test_user,
                entry_number=101,
            )
        assert entry.id is not None, (
            "the ARMED pair carried the INSERT past the DB trigger "
            "(the override's documented purpose)"
        )

        # DISARMED: the seam's end-of-block state — the same INSERT is
        # refused at the DB trigger
        with (
            pytest.raises(Exception) as excinfo,  # noqa: PT011 — the DB trigger's check_violation
            transaction.atomic(),
        ):
            _arm("p316-armed-then-disarmed")
            _disarm()  # the seam's own end-of-block state
            _direct_entry(
                org,
                date(2024, 1, 15),
                test_accounts["1600"],
                test_user,
                entry_number=102,
            )
        assert "GST-locked" in str(excinfo.value), (
            f"the DISARMED pair refused at the DB trigger — got "
            f"{excinfo.value!r}"
        )

    def test_c1b_the_amend_seam_leaves_the_pair_disarmed(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The seam-level proof: after amend_return completes (the full
        flow, the real seam — which sets the pair inside its savepoint
        and now disarms before exiting), a later shell-grade INSERT
        into the locked window in a FRESH transaction is refused."""
        from tests.gst.test_gl_f5_reconciliation_p310 import (
            _current_period,
            _draft_return,
            _fixture,
            _post_all,
        )

        org = test_organisation
        _current_period(org)
        sale, exempt, p_tx, p_txre = _fixture(org, test_accounts)
        _post_all(org, (sale, exempt, p_tx, p_txre), test_user.id)
        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        apportioned = result.apportioned_input_tax or Decimal("0.00")
        assert apportioned > 0
        GSTReturnService.file_return(
            org_id=org.id,
            return_id=row.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P316-1",
        )
        amended = GSTReturnService.amend_return(
            org_id=org.id,
            return_id=row.id,
            reason="P316 — the disarm proof",
            filer_id=test_user.id,
        )
        assert amended.status == "AMENDED"

        # the fresh-transaction shell write into the FILED window is
        # refused (the pair never outlives the seam's block)
        with (
            pytest.raises(Exception) as excinfo,  # noqa: PT011
            transaction.atomic(),
        ):
            _direct_entry(
                org,
                date(2024, 1, 15),
                test_accounts["1600"],
                test_user,
                entry_number=103,
            )
        assert "GST-locked" in str(excinfo.value), (
            f"the post-amend fresh write refused — got {excinfo.value!r}"
        )
