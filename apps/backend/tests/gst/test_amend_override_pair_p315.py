"""P315/Wave A — the B1/B2 register: the amend seam's statutory
reversal rides the §11e GUC override pair (the DB layer's
enforce_gst_period_lock has no exemption concept — the P314 app-layer
exemption alone is defeated at the INSERT when the walk's period_end
candidate sits inside the row's own window), and the behavioral
proofs: the amend posts + the reversal posts with the pair, the
PERIOD_LOCK_OVERRIDE audit row exists (the P131 attribution doctrine),
and an unrelated manual writer into a locked window is still refused.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation

from apps.gst.services import GSTReturnService


@pytest.mark.django_db
class TestTheAmendReversalOverridePairP315:
    def test_b1_amend_posts_the_reversal_with_the_override_pair(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """B2 (the behavioral proof, the P310 family's own shape):
        file a return with an apportionment entry, amend it — the
        reversal ENTRY posts + the SUCCESS lane's disclosure (posted
        true, never silent, never posting_error). This past-period
        fixture's today-first candidate passes the DB trigger on its
        own; the pair's own DB-layer arm is the c1 family's proof in
        test_override_disarm_p316 (the P316 honest re-wording, landed
        P317/D1 after the first re-wording script aborted)."""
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
        assert apportioned > 0, "the fixture must apportion"

        GSTReturnService.file_return(
            org_id=org.id,
            return_id=row.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P315-1",
        )
        from apps.core.models import JournalEntry

        original = (
            JournalEntry.objects.filter(
                org_id=org.id,
                source_type="GST_APPORTIONMENT",
                is_reversed=False,
            )
            .order_by("-id")
            .first()
        )
        assert original is not None, "the filing posted the adjustment"

        amended = GSTReturnService.amend_return(
            org_id=org.id,
            return_id=row.id,
            reason="P315 amend — the reversal rides the override pair",
            filer_id=test_user.id,
        )
        assert amended.status == "AMENDED"
        original.refresh_from_db()
        assert original.is_reversed, (
            "the amend seam's reversal actually POSTED — the original "
            "GST_APPORTIONMENT entry is reversed (the behavioral core; "
            "the pair's own DB-layer arm is the c1 family's proof)"
        )
        declaration = amended.filing_declaration or {}
        amendments = declaration.get("amendments") or []
        assert amendments, "the P151 block appended the amendment record"
        ar = amendments[-1].get("apportionment_reversal") or {}
        assert ar.get("posted") is True, f"the reversal disclosed as posted — got {ar!r}"

    def test_b1b_the_override_is_attributed_in_the_audit_trail(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The P131 doctrine's own evidence: the override pair emits
        the PERIOD_LOCK_OVERRIDE audit row (a legitimate correction is
        distinguishable from misuse BY RECORD)."""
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
        GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        GSTReturnService.file_return(
            org_id=org.id,
            return_id=row.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P315-2",
        )
        GSTReturnService.amend_return(
            org_id=org.id,
            return_id=row.id,
            reason="P315 audit-attribution amend",
            filer_id=test_user.id,
        )
        from apps.core.models import AuditEventLog

        assert AuditEventLog.objects.filter(
            org_id=org.id,
            action="PERIOD_LOCK_OVERRIDE",
        ).exists(), (
            "the override pair's evidence row exists — the attributed "
            "correction is distinguishable by record"
        )

    def test_b1c_an_unrelated_writer_into_a_locked_window_still_refuses(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The override pair is the AMEND SEAM's own: an unrelated
        manual writer into the FILED return's window (no override pair
        set) is still refused — by the app guard
        (assert_not_gst_locked at create_entry, the honest first-line
        defense; the DB trigger's own arm is the c1 family's proof).
        The gate did not open for other writers."""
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
        GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        GSTReturnService.file_return(
            org_id=org.id,
            return_id=row.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P315-3",
        )

        from apps.journal.services import JournalService

        with pytest.raises(Exception) as excinfo:  # noqa: PT011 — the DB trigger's refusal shape
            JournalService.create_entry(
                org_id=org.id,
                entry_date=date(2024, 1, 15),
                source_type="MANUAL",
                lines=[
                    {"account_id": test_accounts["6100"].id, "debit": "10.00", "credit": "0.00"},
                    {"account_id": test_accounts["5000"].id, "debit": "0.00", "credit": "10.00"},
                ],
                user_id=test_user.id,
            )
        assert "GST-locked" in str(excinfo.value) or "locked" in str(excinfo.value).lower(), (
            f"the app guard's refusal — got {excinfo.value!r}"
        )
