"""P264 Wave B — the declaration semantics family (the PR-2/PR-3
validated A03 + A06/N-03 + N-02 + the naive-submitted_at rider +
N-07's line-snapshot preference + A02's channel identity).

The validated bugs (this sandbox at ``200d8aca``, source-confirmed —
the plan: docs/REMEDIATION_PLAN_2026-12-19_P264.md §0):

1. ``declare_document`` (A03): the pre-check ``.first()`` then the
   bare ``.create()`` — a concurrent duplicate declaration passes
   both threads' pre-checks and the loser dies at the unique
   constraint with an IntegrityError → HTTP 500. The view already
   maps ``CoverageError`` to the house 400; the fix gives the race
   loser the SAME typed ``coverage_duplicate_document`` the
   pre-check answers.
2. The bounded columns (N-02): ``document_ref`` VARCHAR(50),
   ``counterparty_name`` 200, ``counterparty_uen`` 20,
   ``evidence_ref`` 100 — the service applied no cap, so an
   over-long value reached PostgreSQL and answered DataError → 500
   (the same untyped-500 class P256 closed for dates and decimals).
3. The promised invariants (A06/N-03): the schema's own table
   comment states "An exclusion without a reason never lands" —
   nothing enforced it; only a standard-rated supply carries GST
   (a ZERO_RATED/EXEMPT/OUT_OF_SCOPE declaration with a GST amount
   is a domain error); net and GST carry the same sign (a credit
   note legitimately negatives BOTH).
4. A naive ``submitted_at`` (the FIX-7 rider): ``USE_TZ=True``
   makes a naive datetime a RuntimeWarning the suite never sees
   (pytest.ini's dead filterwarnings, N-09) — the API contract
   needs the offset.
5. ``_supply_type``'s STANDARD_RATED arm (N-07): it reads the tax
   code's CURRENT rate, never the line's own ``tax_rate`` snapshot
   — a re-rated code reclassifies a historical document.
6. The channel identity (A02): only DELIVERED transmissions set
   channel PEPPOL — a FAILED/REJECTED/PENDING/TRANSMITTING attempt
   read NON_PEPPOL, understating Peppol coverage and hiding failed
   submissions from the coverage read. Channel identity comes from
   ANY attempt; statutory evidence still rides DELIVERED-only.
"""

from __future__ import annotations

import threading
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import pytest
from django.db import connections
from django.test import TransactionTestCase

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 10, 1),
        period_end=date(2026, 12, 31),
        filing_due_date=date(2027, 1, 31),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
        status="COMPUTED",
        filed_at=None,
    )


def _payload(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "direction": "INWARD",
        "document_type": "INVOICE",
        "document_ref": "P264-DEC-1",
        "document_date": "2026-11-15",
        "channel": "NON_PEPPOL",
        "supply_type": "STANDARD_RATED",
        "net_amount": "100.00",
        "gst_amount": "9.00",
    }
    base.update(overrides)
    return base


class TestDeclarationBoundsP264:
    """B2 (N-02) — the typed length caps, exactly the column limits."""

    @pytest.mark.parametrize(
        ("field", "limit"),
        [
            ("document_ref", 50),
            ("counterparty_name", 200),
            ("counterparty_uen", 20),
            ("evidence_ref", 100),
        ],
    )
    def test_over_long_values_refuse_typed(
        self,
        test_organisation: Organisation,
        test_user: Any,
        field: str,
        limit: int,
    ) -> None:
        from apps.peppol.services.coverage_service import (
            CoverageError,
            declare_document,
        )

        ret = _make_return(test_organisation)
        with pytest.raises(CoverageError) as exc_info:
            declare_document(
                org=test_organisation,
                gst_return=ret,
                payload=_payload(
                    **{
                        "document_ref": "P264-LEN-1",
                        "counterparty_uen": None,
                        "evidence_ref": None,
                        field: "X" * (limit + 1),
                    }
                ),
                user=test_user,
            )
        assert exc_info.value.code == f"coverage_{field}_too_long", (
            f"an over-long {field} must refuse typed (the column is "
            f"VARCHAR({limit}); the pre-P264 shape answered DataError → 500)"
        )

    def test_at_limit_values_pass(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The boundary itself is legal — a 50-char ref imports."""
        from apps.peppol.services.coverage_service import declare_document

        ret = _make_return(test_organisation)
        row = declare_document(
            org=test_organisation,
            gst_return=ret,
            payload=_payload(document_ref="R" * 50),
            user=test_user,
        )
        assert len(row.document_ref) == 50


class TestDeclarationInvariantsP264:
    """B3 (A06/N-03) — the invariants the schema comment promises."""

    def test_out_of_scope_requires_exclusion_reason(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        from apps.peppol.services.coverage_service import (
            CoverageError,
            declare_document,
        )

        ret = _make_return(test_organisation)
        with pytest.raises(CoverageError) as exc_info:
            declare_document(
                org=test_organisation,
                gst_return=ret,
                payload=_payload(supply_type="OUT_OF_SCOPE", gst_amount="0"),
                user=test_user,
            )
        assert exc_info.value.code == "coverage_exclusion_reason_required"

    def test_non_standard_rated_cannot_carry_gst(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        from apps.peppol.services.coverage_service import (
            CoverageError,
            declare_document,
        )

        ret = _make_return(test_organisation)
        with pytest.raises(CoverageError) as exc_info:
            declare_document(
                org=test_organisation,
                gst_return=ret,
                payload=_payload(supply_type="ZERO_RATED", gst_amount="9.00"),
                user=test_user,
            )
        assert exc_info.value.code == "coverage_gst_not_allowed"

    def test_opposite_signs_refuse(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        from apps.peppol.services.coverage_service import (
            CoverageError,
            declare_document,
        )

        ret = _make_return(test_organisation)
        with pytest.raises(CoverageError) as exc_info:
            declare_document(
                org=test_organisation,
                gst_return=ret,
                payload=_payload(net_amount="100.00", gst_amount="-9.00"),
                user=test_user,
            )
        assert exc_info.value.code == "coverage_amount_sign_mismatch"

    def test_a_credit_note_legitimately_negatives_both(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The sign control: a credit note carries negative net AND
        negative GST — the same-sign shape is always legal."""
        from apps.peppol.services.coverage_service import declare_document

        ret = _make_return(test_organisation)
        row = declare_document(
            org=test_organisation,
            gst_return=ret,
            payload=_payload(
                document_ref="P264-CN-1",
                document_type="CREDIT_NOTE",
                net_amount="-100.00",
                gst_amount="-9.00",
            ),
            user=test_user,
        )
        assert row.net_amount == Decimal("-100.00")
        assert row.gst_amount == Decimal("-9.00")


class TestNaiveSubmittedAtP264:
    """B4 — the timezone-aware contract (USE_TZ=True)."""

    def test_naive_submitted_at_refuses_typed(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        from apps.peppol.services.coverage_service import (
            CoverageError,
            declare_document,
        )

        ret = _make_return(test_organisation)
        with pytest.raises(CoverageError) as exc_info:
            declare_document(
                org=test_organisation,
                gst_return=ret,
                payload=_payload(submitted_at="2026-11-20T10:00:00"),
                user=test_user,
            )
        assert exc_info.value.code == "coverage_submitted_at_naive"

    def test_offset_submitted_at_passes(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        from apps.peppol.services.coverage_service import declare_document

        ret = _make_return(test_organisation)
        row = declare_document(
            org=test_organisation,
            gst_return=ret,
            payload=_payload(submitted_at="2026-11-20T10:00:00+08:00"),
            user=test_user,
        )
        assert row.submitted_at is not None
        assert row.submitted_at.utcoffset() is not None


class TestSupplyTypeSnapshotP264:
    """B5 (N-07) — the line's own rate snapshot wins over the code's
    CURRENT rate (a re-rated code must not reclassify a historical
    document)."""

    @staticmethod
    def _contact(org: Organisation) -> Any:
        from apps.core.models import Contact

        return Contact.objects.create(
            org=org,
            contact_type="CUSTOMER",
            name=f"Buyer {org.id}",
        )

    def test_the_line_snapshot_wins_over_the_code_rate(
        self, test_organisation: Organisation
    ) -> None:
        from apps.core.models import Account, InvoiceDocument, InvoiceLine, TaxCode

        code = TaxCode.objects.create(
            org=test_organisation,
            code="ZRHIST",
            name="P264 re-rated export code (now zero)",
            rate=Decimal("0.0000"),
            is_gst_charged=True,
            is_input=False,
            is_output=True,
            effective_from=date(2026, 1, 1),
        )
        account = Account.objects.filter(
            org=test_organisation, account_type="INCOME"
        ).first()
        if account is None:
            account = Account.objects.create(
                org=test_organisation,
                code="4999",
                name="P264 Fixture Revenue",
                account_type="INCOME",
            )
        doc = InvoiceDocument.objects.create(
            org=test_organisation,
            contact=self._contact(test_organisation),
            document_number="INV-P264-SNAP",
            document_type="SALES_INVOICE",
            status="APPROVED",
            issue_date=date(2026, 11, 10),
            due_date=date(2026, 12, 10),
            currency="SGD",
            total_excl=Decimal("100.0000"),
            gst_total=Decimal("0"),
            total_incl=Decimal("100.0000"),
        )
        InvoiceLine.objects.create(
            org=test_organisation,
            document=doc,
            line_number=1,
            description="the 2023 line charged at 8% under the code's own history",
            account=account,
            quantity=Decimal("1"),
            unit_price=Decimal("100.0000"),
            tax_code=code,
            tax_rate=Decimal("0.0800"),  # the snapshot: actually charged 8%
            line_amount=Decimal("100.0000"),
            gst_amount=Decimal("0"),
            total_amount=Decimal("100.0000"),
        )
        from apps.peppol.services.coverage_service import _supply_type

        assert _supply_type(doc) == "STANDARD_RATED", (
            "N-07 RED: the line's own tax_rate snapshot (8%) must win "
            f"over the code's CURRENT zero rate (got {_supply_type(doc)} — "
            "the pre-P264 arm read tax_code.rate and reclassified the "
            "historical document as ZERO_RATED)"
        )


class TestChannelIdentityP264:
    """B6 (A02) — the channel identity comes from ANY attempt; the
    statutory evidence still rides DELIVERED-only."""

    @staticmethod
    def _contact(org: Organisation) -> Any:
        from apps.core.models import Contact

        return Contact.objects.create(
            org=org,
            contact_type="CUSTOMER",
            name=f"Buyer {org.id}",
        )

    def test_failed_attempt_keeps_peppol_channel_without_evidence(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        from apps.core.models import Account, InvoiceDocument, InvoiceLine, TaxCode
        from apps.peppol.models import PeppolTransmissionLog
        from apps.peppol.services.coverage_service import (
            build_coverage_ledger,
            coverage_position,
        )

        code = TaxCode.objects.create(
            org=test_organisation,
            code="SRP264",
            name="P264 standard rate",
            rate=Decimal("0.0900"),
            is_gst_charged=True,
            is_input=False,
            is_output=True,
            effective_from=date(2026, 1, 1),
        )
        account = Account.objects.filter(
            org=test_organisation, account_type="INCOME"
        ).first()
        if account is None:
            account = Account.objects.create(
                org=test_organisation,
                code="4997",
                name="P264 Fixture Revenue",
                account_type="INCOME",
            )
        doc = InvoiceDocument.objects.create(
            org=test_organisation,
            contact=self._contact(test_organisation),
            document_number="INV-P264-FAIL",
            document_type="SALES_INVOICE",
            status="SENT",
            issue_date=date(2026, 11, 10),
            due_date=date(2026, 12, 10),
            currency="SGD",
            total_excl=Decimal("100.0000"),
            gst_total=Decimal("9.0000"),
            total_incl=Decimal("109.0000"),
        )
        InvoiceLine.objects.create(
            org=test_organisation,
            document=doc,
            line_number=1,
            description="P264 line",
            account=account,
            quantity=Decimal("1"),
            unit_price=Decimal("100.0000"),
            tax_code=code,
            tax_rate=Decimal("0.0900"),
            line_amount=Decimal("100.0000"),
            gst_amount=Decimal("9.0000"),
            total_amount=Decimal("109.0000"),
        )
        PeppolTransmissionLog.objects.create(
            org=test_organisation,
            document_id=doc.id,
            attempt_number=1,
            status="FAILED",
            transmitted_at=datetime(2026, 11, 11, 8, 0, 0),
        )

        ret = _make_return(test_organisation)
        rows = build_coverage_ledger(test_organisation, ret)
        target = [r for r in rows if r.document_ref == "INV-P264-FAIL"]
        assert target, "the SENT document must materialise a ledger row"
        row = target[0]
        assert row.channel == "PEPPOL", (
            "A02 RED: a FAILED Peppol attempt is still a Peppol send — "
            f"the channel must read PEPPOL (got {row.channel}; the "
            "pre-P264 shape recorded NON_PEPPOL and hid the failed "
            "submission from the coverage read)"
        )
        assert row.evidence_ref is None, (
            "evidence still rides DELIVERED-only — a failed attempt "
            "carries no statutory submission reference"
        )
        position = coverage_position(test_organisation, ret)
        payload_row = [
            r for r in position["rows"] if r["document_ref"] == "INV-P264-FAIL"
        ][0]
        assert payload_row["submission_status"] != "SUBMITTED", (
            "the P263 DECLARED/PENDING family stays honest — a failed "
            "attempt is not a statutory submission"
        )

    def test_delivered_attempt_still_carries_the_evidence(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The control: the DELIVERED path is unchanged (channel
        PEPPOL + the IRAS submission reference)."""
        from apps.core.models import Account, InvoiceDocument, InvoiceLine, TaxCode
        from apps.peppol.models import PeppolTransmissionLog
        from apps.peppol.services.coverage_service import build_coverage_ledger

        code = TaxCode.objects.create(
            org=test_organisation,
            code="SRP264B",
            name="P264 standard rate B",
            rate=Decimal("0.0900"),
            is_gst_charged=True,
            is_input=False,
            is_output=True,
            effective_from=date(2026, 1, 1),
        )
        account = Account.objects.filter(
            org=test_organisation, account_type="INCOME"
        ).first()
        if account is None:
            account = Account.objects.create(
                org=test_organisation,
                code="4996",
                name="P264 Fixture Revenue B",
                account_type="INCOME",
            )
        doc = InvoiceDocument.objects.create(
            org=test_organisation,
            contact=self._contact(test_organisation),
            document_number="INV-P264-DLV",
            document_type="SALES_INVOICE",
            status="SENT",
            issue_date=date(2026, 11, 10),
            due_date=date(2026, 12, 10),
            currency="SGD",
            total_excl=Decimal("100.0000"),
            gst_total=Decimal("9.0000"),
            total_incl=Decimal("109.0000"),
        )
        InvoiceLine.objects.create(
            org=test_organisation,
            document=doc,
            line_number=1,
            description="P264 line B",
            account=account,
            quantity=Decimal("1"),
            unit_price=Decimal("100.0000"),
            tax_code=code,
            tax_rate=Decimal("0.0900"),
            line_amount=Decimal("100.0000"),
            gst_amount=Decimal("9.0000"),
            total_amount=Decimal("109.0000"),
        )
        PeppolTransmissionLog.objects.create(
            org=test_organisation,
            document_id=doc.id,
            attempt_number=1,
            status="DELIVERED",
            transmitted_at=datetime(2026, 11, 11, 8, 0, 0),
            iras_submission_id="IRAS-P264-DLV",
        )

        ret = _make_return(test_organisation)
        rows = build_coverage_ledger(test_organisation, ret)
        row = [r for r in rows if r.document_ref == "INV-P264-DLV"][0]
        assert row.channel == "PEPPOL"
        assert row.evidence_ref == "IRAS-P264-DLV"


class DeclarationRaceP264(TransactionTestCase):
    """B1 (A03) — the genuine race: two threads, two connections, a
    barrier before the create. The loser must answer the SAME typed
    refusal the pre-check answers (never an IntegrityError → 500)."""

    def tearDown(self) -> None:
        # the explicit cleanup: pytest-django's TransactionTestCase
        # flush covers only MANAGED tables, and this repo's models are
        # unmanaged (SQL-First) — leftover rows past a failed run are
        # the --reuse-db pollution class this wave's own RED phase
        # caught (the r3 idempotence row). A plain ORM delete is
        # refused here by design (the rung's coverage_guard_manual_
        # evidence trigger — append-only evidence), so the cleanup
        # rides a SCOPED truncate of exactly the tables this test
        # creates (both FK-partners in ONE statement — never CASCADE:
        # a CASCADE from core.organisation would truncate EVERY
        # org-referencing table, including the org-NULL SYSTEM rows
        # the seed owns); the org row then drops through its own ON
        # DELETE CASCADE against empty children.
        from django.db import connection

        with connection.cursor() as cursor:
            # P278 (the v1.2.94 retention rung): the org's ON DELETE
            # CASCADE is now RESTRICT on the statutory families — the
            # return row must drop FIRST (replica mode: the trigger
            # family is bypassed for the committed-world cleanup, the
            # P179 idiom), then the org goes through plain delete.
            cursor.execute("SET session_replication_role = replica")
            # the coverage table only: nothing references it, and its
            # manual rows refuse plain DELETEs (the append-only trigger)
            cursor.execute("TRUNCATE gst.invoicenow_coverage_document")
            cursor.execute(
                'DELETE FROM gst."return" WHERE org_id IN '
                "(SELECT id FROM core.organisation "
                "WHERE name = 'P264 Race Org')"
            )
            cursor.execute(
                "DELETE FROM core.organisation WHERE name = 'P264 Race Org'"
            )
            cursor.execute("SET session_replication_role = DEFAULT")
        super().tearDown()

    def test_concurrent_duplicate_yields_one_row_one_typed_error(self) -> None:
        from apps.core.models import AppUser, Organisation
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import (
            CoverageError,
            declare_document,
        )

        user = AppUser.objects.filter(is_active=True).first()
        org = Organisation.objects.create(name="P264 Race Org")
        ret = _make_return(org)
        payload = _payload(document_ref="P264-RACE-1")

        results: list[Any] = []
        errors: list[str] = []
        barrier = threading.Barrier(2)

        def worker() -> None:
            try:
                barrier.wait(timeout=15)
                results.append(
                    declare_document(
                        org=org, gst_return=ret, payload=payload, user=user
                    )
                )
            except CoverageError as exc:
                errors.append(exc.code)
            except Exception as exc:  # noqa: BLE001 — the race contract names ANY loser shape
                errors.append(f"UNEXPECTED:{type(exc).__name__}:{exc}")
            finally:
                connections.close_all()

        threads = [threading.Thread(target=worker) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)

        assert len(results) == 1, (
            f"exactly one declaration may land (got {len(results)}); "
            f"errors: {errors}"
        )
        assert errors == ["coverage_duplicate_document"], (
            "the race loser must answer the SAME typed refusal the "
            f"pre-check answers (got {errors!r} — the pre-P264 shape "
            "answered IntegrityError → HTTP 500)"
        )
        assert (
            InvoiceNowCoverageDocument.objects.filter(
                org=org, gst_return=ret
            ).count()
            == 1
        )
