"""P145 — the FILING-GATE TRIPLET (audit 1's H-02).

The 2026-12-09 independent audit (finding H-02, High, Reasoned):
a DRAFT (never-computed) or not-yet-ended return can be "filed"
with one click, locking the ledger period via the §11f DB trigger
that only a DBA override can undo. Three gaps:

- ``FILEABLE_STATUSES`` included ``"DRAFT"`` — a shell period with
  all-zero boxes could reach ``FILED`` (a false nil return);
- ``file_return`` never checked that ``period_end`` has passed —
  an OPEN period can be filed while its books are still live;
- no staleness check — the ledger can change after
  ``computed_at`` and the filed figures silently diverge from
  the books.

The UI compounded it (audit H-02/H-03): the File button was
disabled only at ``FILED`` and mutated with one click, no
confirmation. This suite pins the SERVICE-side triplet (the UI
half rides the vitest batch):

1. filing from DRAFT is refused (compute first);
2. filing while the period is still open is refused
   (``timezone.localdate() <= period_end`` — the SGT date-line
   doctrine);
3. filing a STALE computation is refused — any document dated in
   the period written after ``computed_at``, or any journal entry
   dated in the period posted after it (the audit's own shape:
   "refuse when any document/journal dated in the period is newer
   than computed_at");
4. the clean closed-period path still files (zero regression).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, Organisation, TaxCode

pytestmark = pytest.mark.django_db


def _base_return(org, *, status: str, period_start: date, period_end: date,
                 computed_at=None) -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=period_start,
        period_end=period_end,
        filing_due_date=period_end + timedelta(days=30),
        status=status,
        computed_at=computed_at,
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )


class TestFilingGateTripletP145:
    def test_filing_from_draft_is_refused(self, test_organisation, test_user) -> None:
        """Gate 1: a never-computed return cannot be filed — the
        all-zeros shell class is closed. The message names the
        remedy (the compute step)."""
        ret = _base_return(
            test_organisation,
            status="DRAFT",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
        )
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert "DRAFT" in str(excinfo.value)

    def test_filing_while_the_period_is_open_is_refused(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Gate 2: a period whose end has not passed cannot be filed —
        the books are still open. The message names the first
        fileable day."""
        today = timezone.localdate()
        ret = _base_return(
            test_organisation,
            status="COMPUTED",
            period_start=today - timedelta(days=30),
            period_end=today + timedelta(days=1),
            computed_at=timezone.now(),
        )
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert "period" in str(excinfo.value).lower()

    def test_filing_an_ended_period_is_allowed(self, test_organisation, test_user) -> None:
        """The zero-regression pin: a COMPUTED return for a closed
        period with no post-compute writes still files."""
        ret = _base_return(
            test_organisation,
            status="COMPUTED",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            computed_at=timezone.now(),
        )
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"

    def test_a_stale_computation_is_refused(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """Gate 3: a document dated inside the period but written
        AFTER computed_at makes the computation stale — the filed
        figures would diverge from the books. Refused with the
        recompute remedy."""
        from tests.conftest import create_test_contact, create_test_invoice

        org = test_organisation
        # The return computed YESTERDAY for the closed 2024 period.
        ret = _base_return(
            org,
            status="COMPUTED",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            computed_at=timezone.now() - timedelta(days=1),
        )
        # A document dated INSIDE the period, written NOW (updated_at
        # after computed_at) — the books moved after the compute.
        contact = create_test_contact(org, is_customer=False)
        create_test_invoice(
            org,
            contact,
            document_type="PURCHASE_INVOICE",
            issue_date=date(2024, 1, 20),
            due_date=date(2024, 2, 20),
            status="APPROVED",
            total_excl=Decimal("100.00"),
            gst_total=Decimal("9.00"),
            total_incl=Decimal("109.00"),
            document_number="PUR-P145-STALE-1",
            currency="SGD",
        )
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=org.id, return_id=ret.id, filed_by_id=test_user.id
            )
        assert "recompute" in str(excinfo.value).lower()

    def test_a_stale_computation_recomputed_then_filed_still_files(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The gate's designed exit: after the post-compute write, a
        RECOMPUTE refreshes computed_at and the filing goes through
        (generate_f5's force path on a COMPUTED row)."""
        from tests.conftest import create_test_contact, create_test_invoice
        from tests.gst.test_rc_apportionment_p120 import _line, _purchase, _rs_code

        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        rs = _rs_code(org)
        # A sale in the period so the recompute has a real basis.
        doc = create_test_invoice(
            org,
            contact,
            document_type="SALES_INVOICE",
            issue_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            status="APPROVED",
            total_excl=Decimal("1000.00"),
            gst_total=Decimal("90.00"),
            total_incl=Decimal("1090.00"),
            document_number="INV-P145-RECOMPUTE-1",
            currency="SGD",
        )
        from apps.core.models import TaxCode

        _line(
            org,
            doc,
            TaxCode.objects.filter(org=org, code="SR").first() or test_tax_codes["SR"],
            test_accounts["4000"],
            Decimal("1000.00"),
            Decimal("90.00"),
        )
        ret = _base_return(
            org,
            status="COMPUTED",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            computed_at=timezone.now() - timedelta(days=1),
        )
        # The stale write: an RS purchase dated in the period, written now.
        _purchase(org, contact, rs, test_accounts["5000"],
                  Decimal("500.00"), Decimal("45.00"))
        with pytest.raises(ValidationError):
            GSTReturnService.file_return(
                org_id=org.id, return_id=ret.id, filed_by_id=test_user.id
            )
        # The designed exit: force the recompute, then file. P208
        # (F-06): the recomputed return carries a nonzero
        # box13_gl_variance (the fixture's GL-vs-document divergence)
        # — the filing now rides the REVIEWED attestation (the variance
        # gate's own doctrine: the review transition IS the
        # attestation the compute's warning demands).
        recomputed = GSTReturnService.generate_f5(
            org_id=org.id, return_id=ret.id, force_recalculate=True
        )
        assert recomputed.status == "COMPUTED"
        GSTReturnService.review_return(
            org_id=org.id, return_id=ret.id, reviewed_by_id=test_user.id
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=ret.id, filed_by_id=test_user.id
        )
        assert filed.status == "FILED"

    def test_the_dropped_draft_status_is_pinned(self) -> None:
        """The static contract: DRAFT is no longer fileable — the
        allow-list is exactly {COMPUTED, REVIEWED}."""
        from apps.gst.services.return_service import FILEABLE_STATUSES

        assert "DRAFT" not in FILEABLE_STATUSES, (
            "audit 1's H-02: a never-computed return must not be fileable"
        )
        assert frozenset({"COMPUTED", "REVIEWED"}) == FILEABLE_STATUSES
