"""P231 / Leg A — the F7 supersession family (the register's first
statutory redesign; the finding LSG9-M03, validated at source this
session).

The pre-fix posture (confirmed on the P230 tree):

- ``request_f7`` idempotence returns ANY existing F7 for the period —
  including a terminal FILED one (the ``existing`` query carries no
  status filter): a second request after the first F7 filed RETURNS
  THE FILED UUID (report 6's live reproduction) instead of minting
  the successor the IRAS flow demands.
- The table-level ``UNIQUE(org_id, return_type, period_start,
  period_end)`` blocks successive F7s outright — the historical FILED
  F7 and the next correction cannot coexist.
- The F7 row carries NO ``source_return_id`` (the lineage lives only
  in a notes string), NO ``requested_at``, NO revision identity —
  and ``propose_f7_figures`` sources the F5 with ``.order_by(
  "created_at").first()`` (F5-centred: an F8 source or an
  F7-corrects-F7 chain is invisible to the proposal).
- ``file_return`` NEVER consults ``filing_due_date`` — an expired
  F7 request (IRAS: submit within 14 days of the request or it is
  deleted; an IRAS officer may set a different deadline) stays
  locally fileable forever.
- Filing an F7 never stamps its source — the superseded F5/F7/F8
  keeps status FILED (the ``amend_return`` transition exists but is
  never driven by the F7's own filing).

The statutory basis (IRAS "Correcting Errors Made in GST Return
(Filing GST F7)", the p111 header's own re-verification): the F7 is
due within 14 days of the request; the F7 replaces the previously
filed F5, F7 or F8 and carries REVISED figures; successive
corrections are successive F7s; an IRAS auditor may provide a
different deadline.

The fix this wave (schema rung v1.2.73 — ``source_return_id`` +
``requested_at`` + ``revision_no`` + the unique-constraint split;
see ``docs/REMEDIATION_PLAN_2026-12-16_P231.md`` and
``docs/ADR-P231-F7-supersession.md``).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone as dj_timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.serializers import GSTReturnDetailSerializer
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models.app_user import AppUser

pytestmark = pytest.mark.django_db

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the fixture figures (the p111 shape): satisfy the derived-box
# CHECKs at FILED — box4 = box1+2+3, box8 = box6-box7, box18 = box8,
# box20 = 18+19
_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


def _filed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
    """A FILED F5 (direct ORM — the generation/filing path is not
    under test; the period row is the substrate)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=28),
        status="FILED",
        filing_declaration={"amendments": []},
        **_FILED_BOXES,
    )


def _filed_f8(org: Organisation, start: date, end: date) -> GSTReturn:
    """A FILED F8 (the final-return segment — the F8→F7 lineage's
    source candidate)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F8",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=28),
        status="FILED",
        filing_declaration={"amendments": []},
        **_FILED_BOXES,
    )


def _computed(f7: GSTReturn) -> GSTReturn:
    """The DRAFT→COMPUTED transition (direct ORM — the compute path
    is not under test; the fileable status is the substrate)."""
    f7.status = "COMPUTED"
    f7.computed_at = dj_timezone.now()
    f7.save(update_fields=["status", "computed_at"])
    f7.refresh_from_db()
    return f7


def _file_f7(org: Organisation, f7: GSTReturn, actor: AppUser) -> GSTReturn:
    return GSTReturnService.file_return(
        org_id=org.id,
        return_id=f7.id,
        filed_by_id=actor.id,
        filing_reference="IRAS-P231-F7",
    )


@pytest.fixture
def jan_filed(test_organisation: Organisation) -> GSTReturn:
    return _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))


# ---------------------------------------------------------------------------
# a — the successive-supersession family
# ---------------------------------------------------------------------------


class TestSuccessiveSupersessionP231:
    def test_a1_a_second_request_after_the_first_f7_filed_mints_a_new_draft(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """THE headline defect: the F5→F7→F7 chain must produce
        DISTINCT linked records — a second request after the first F7
        FILED mints a NEW DRAFT F7 (never the terminal UUID's reuse,
        never an IntegrityError)."""
        first = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="first correction: Box 1 overstated by 2000",
        )
        filed_first = _file_f7(test_organisation, _computed(first), test_user)
        assert filed_first.status == "FILED"
        # the second correction: the request names the CURRENT filed
        # record for the period (the just-filed F7 — myTax's latest)
        second = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_first.id,
            reason="second correction: Box 6 credit-note reversal",
        )
        assert second.id != filed_first.id, (
            "a terminal FILED F7 must never be reused as the next request's row"
        )
        assert second.status == "DRAFT"
        assert second.return_type == "F7"
        assert second.period_start == jan_filed.period_start

    def test_a2_the_lineage_triple_is_stamped(
        self, test_organisation: Organisation, jan_filed: GSTReturn
    ) -> None:
        """source_return_id → the filed source; requested_at → now;
        revision_no → the period's F7 sequence (1-based)."""
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="output tax error on INV-00042",
        )
        assert f7.source_return_id == jan_filed.id
        assert f7.requested_at is not None
        assert f7.revision_no == 1

    def test_a2b_the_successor_revision_increments(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The F5→F7→F7 chain: the successor F7 carries revision 2 and
        sources the just-filed F7 (the period's latest filed record)."""
        first = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="first correction",
        )
        filed_first = _file_f7(test_organisation, _computed(first), test_user)
        second = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_first.id,
            reason="second correction",
        )
        assert second.revision_no == 2
        assert second.source_return_id == filed_first.id

    def test_a3_the_unique_split_historical_f7s_coexist_one_active(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The constraint semantics at the DB level: a second ACTIVE
        (DRAFT) F7 for the period refuses (the partial unique); a
        second TERMINAL (FILED) F7 row lands fine (the historical
        record is preserved — the plain table-level unique is gone)."""
        first = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the historical F7",
        )
        filed_first = _file_f7(test_organisation, _computed(first), test_user)
        # (a) the historical FILED F7 + a new DRAFT coexist
        GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_first.id,
            reason="the active successor",
        )
        assert (
            GSTReturn.objects.filter(
                org=test_organisation,
                return_type="F7",
                period_start=jan_filed.period_start,
                period_end=jan_filed.period_end,
            ).count()
            == 2
        ), "the historical FILED F7 and the ACTIVE DRAFT coexist"
        # (b) a second ACTIVE row for the same period refuses at the
        # constraint (the service returns the existing draft first —
        # the direct ORM insert is the constraint's own pin; the
        # savepoint keeps the outer transaction usable after the
        # refusal — the poisoned-atomic class)
        with pytest.raises(IntegrityError), transaction.atomic():
            GSTReturn.objects.create(
                org=test_organisation,
                return_type="F7",
                period_start=jan_filed.period_start,
                period_end=jan_filed.period_end,
                filing_due_date=date(2026, 2, 28),
                status="DRAFT",
            )
        # (c) F5/F8 keep the old semantics: a second F5 for the same
        # period (any status) still refuses
        with pytest.raises(IntegrityError), transaction.atomic():
            GSTReturn.objects.create(
                org=test_organisation,
                return_type="F5",
                period_start=jan_filed.period_start,
                period_end=jan_filed.period_end,
                filing_due_date=date(2026, 2, 28),
                status="DRAFT",
            )


# ---------------------------------------------------------------------------
# b — the 14-day expiry family
# ---------------------------------------------------------------------------


class TestTheFourteenDayExpiryP231:
    def _draft_f7(
        self, org: Organisation, source: GSTReturn, due: date
    ) -> GSTReturn:
        return GSTReturn.objects.create(
            org=org,
            return_type="F7",
            period_start=source.period_start,
            period_end=source.period_end,
            filing_due_date=due,
            status="COMPUTED",
            computed_at=dj_timezone.now(),
        )

    def test_b1_the_day_after_the_deadline_refuses(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """IRAS: submit the F7 within 14 days of the request or the
        request is deleted — an expired request refuses at the filing
        seam with the TYPED f7_request_expired."""
        expired = self._draft_f7(
            test_organisation, jan_filed, dj_timezone.localdate() - timedelta(days=1)
        )
        with pytest.raises(ValidationError) as raised:
            _file_f7(test_organisation, expired, test_user)
        assert raised.value.code == "f7_request_expired"

    def test_b2_filing_on_the_deadline_succeeds(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The day-14 boundary: filing ON the due date is inside the
        window (the honest control — the request's own 14th day)."""
        due_today = self._draft_f7(test_organisation, jan_filed, dj_timezone.localdate())
        filed = _file_f7(test_organisation, due_today, test_user)
        assert filed.status == "FILED"

    def test_b3_the_auditor_extension_reopens_the_filing(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The IRAS officer's different deadline: the extension seam
        moves the request's due date with an evidence trail — the
        filing then succeeds."""
        expired = self._draft_f7(
            test_organisation, jan_filed, dj_timezone.localdate() - timedelta(days=1)
        )
        GSTReturnService.extend_f7_deadline(
            org_id=test_organisation.id,
            f7_return_id=expired.id,
            new_deadline=dj_timezone.localdate() + timedelta(days=7),
            reason="IRAS officer extended per correspondence CASE-2026-0042",
        )
        filed = _file_f7(test_organisation, expired, test_user)
        assert filed.status == "FILED"

    def test_b4_the_extension_contract(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The evidence trail is required (the P179 doctrine) and the
        extension only touches an ACTIVE F7 — a terminal row refuses."""
        active = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the active request",
        )
        with pytest.raises(ValidationError):
            GSTReturnService.extend_f7_deadline(
                org_id=test_organisation.id,
                f7_return_id=active.id,
                new_deadline=dj_timezone.localdate() + timedelta(days=7),
                reason="   ",
            )
        filed = _file_f7(test_organisation, _computed(active), test_user)
        with pytest.raises(ValidationError):
            GSTReturnService.extend_f7_deadline(
                org_id=test_organisation.id,
                f7_return_id=filed.id,
                new_deadline=dj_timezone.localdate() + timedelta(days=7),
                reason="IRAS officer extended per CASE-2026-0043",
            )


# ---------------------------------------------------------------------------
# c — the supersession stamping family
# ---------------------------------------------------------------------------


class TestTheSupersessionStampP231:
    def test_c1_filing_the_f7_amends_the_source(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The F7's FILED transition stamps its SOURCE: status →
        AMENDED, the notes line, and the declaration's amendments
        entry — the amend_return shape, driven by the F7's own filing
        (one transaction)."""
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="Box 1 overstated by 2000",
        )
        _file_f7(test_organisation, _computed(f7), test_user)
        jan_filed.refresh_from_db()
        assert jan_filed.status == "AMENDED", (
            "the superseded source must not keep the FILED status"
        )
        assert "Amendment" in (jan_filed.notes or "")
        amendments = (jan_filed.filing_declaration or {}).get("amendments")
        assert amendments, "the declaration's amendments array gains the entry"
        assert any(str(f7.id) in str(entry) for entry in amendments), (
            "the amendment entry names the F7 that superseded the source"
        )

    def test_c2_a_legacy_null_source_f7_still_files(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The legacy tolerance: a pre-rung F7 row (source_return_id
        NULL) files without the stamping path crashing — the honest
        control for the back-compat book."""
        legacy = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F7",
            period_start=jan_filed.period_start,
            period_end=jan_filed.period_end,
            filing_due_date=dj_timezone.localdate(),
            status="COMPUTED",
            computed_at=dj_timezone.now(),
        )
        filed = _file_f7(test_organisation, legacy, test_user)
        assert filed.status == "FILED"


# ---------------------------------------------------------------------------
# d — the stale-source refusal
# ---------------------------------------------------------------------------


class TestTheStaleSourceRefusalP231:
    def test_d1_a_request_against_a_stale_source_refuses(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The lineage tracks myTax's LATEST: when a newer filed
        record exists for the period, a request naming the OLDER one
        refuses (the typed stale_f7_source) instead of silently
        forking the lineage off a superseded record."""
        first = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the first correction",
        )
        _file_f7(test_organisation, _computed(first), test_user)
        # the stale request: names the ORIGINAL F5 while the filed F7
        # is the period's latest filed record
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.request_f7(
                org_id=test_organisation.id,
                return_id=jan_filed.id,
                reason="a stale-source request",
            )
        assert raised.value.code == "stale_f7_source"


# ---------------------------------------------------------------------------
# e — the proposal lineage family
# ---------------------------------------------------------------------------


class TestTheProposalLineageP231:
    def test_e1_the_f8_source_proposal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The F8→F7 lineage: an F7 requested on a FILED F8 sides the
        F8's own figures in the proposal (never "no FILED F5 exists")."""
        feb_filed_f8 = _filed_f8(
            test_organisation, date(2026, 2, 1), date(2026, 2, 28)
        )
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=feb_filed_f8.id,
            reason="the final segment's Box 6 was understated",
        )
        proposal = GSTReturnService.propose_f7_figures(
            org_id=test_organisation.id, f7_return_id=f7.id
        )
        assert proposal["source_return"] == str(feb_filed_f8.id)
        assert proposal["source_status"] == "FILED"
        box1 = next(b for b in proposal["boxes"] if b["box"].startswith("box1_"))
        assert box1["filed"] == "10000.0000", (
            "the proposal sides the F8 source's own filed figures"
        )

    def test_e2_the_legacy_fallback_sides_the_latest_filed(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A legacy-shaped F7 row (source_return_id NULL — the
        pre-rung book) falls back to the LATEST filed return of ANY
        type for the period (the F5-centred .first() goes)."""
        feb_filed_f8 = _filed_f8(
            test_organisation, date(2026, 2, 1), date(2026, 2, 28)
        )
        legacy = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F7",
            period_start=feb_filed_f8.period_start,
            period_end=feb_filed_f8.period_end,
            filing_due_date=dj_timezone.localdate() + timedelta(days=14),
            status="DRAFT",
        )
        proposal = GSTReturnService.propose_f7_figures(
            org_id=test_organisation.id, f7_return_id=legacy.id
        )
        assert proposal["source_return"] == str(feb_filed_f8.id), (
            "the fallback resolves the period's latest filed record of ANY type"
        )


# ---------------------------------------------------------------------------
# f — the schema-source + serializer pins
# ---------------------------------------------------------------------------


class TestTheSchemaSourcePinsP231:
    @pytest.fixture(scope="class")
    def schema_sql(self) -> str:
        return SCHEMA.read_text()

    def test_f1_the_rung_literals(self, schema_sql: str) -> None:
        """The p18 source-level doctrine: the schema file is the
        single source of truth — the rung's columns, the constraint
        drop, and the two partial uniques must all be present."""
        # the rung section (the v1.2.73 marker)
        rung_at = schema_sql.index("v1.2.73")
        rung = schema_sql[rung_at:]
        assert "ADD COLUMN IF NOT EXISTS source_return_id" in rung
        assert "ADD COLUMN IF NOT EXISTS requested_at" in rung
        assert "ADD COLUMN IF NOT EXISTS revision_no" in rung
        assert (
            "DROP CONSTRAINT IF EXISTS "
            "return_org_id_return_type_period_start_period_end_key" in rung
        )
        assert "uq_gst_return_f5_f8_period" in rung
        assert "uq_gst_return_f7_active" in rung
        assert "WHERE return_type IN ('F5', 'F8')" in rung
        assert "WHERE return_type = 'F7' AND status IN ('DRAFT', 'COMPUTED', 'REVIEWED')" in rung
        # the CREATE TABLE section carries the columns + the inline
        # table-level UNIQUE is gone (the partial uniques replace it)
        table_at = schema_sql.index("CREATE TABLE gst.return")
        table_end = schema_sql.index("COMMENT ON TABLE gst.return")
        table_sql = schema_sql[table_at:table_end]
        assert "source_return_id" in table_sql
        assert "requested_at" in table_sql
        assert "revision_no" in table_sql
        assert "UNIQUE(org_id, return_type, period_start, period_end)" not in table_sql, (
            "the plain table-level unique is replaced by the two partial uniques"
        )
        assert "uq_gst_return_f5_f8_period" in table_sql
        assert "uq_gst_return_f7_active" in table_sql

    def test_f2_the_serializer_exposes_the_lineage_triple(
        self, test_organisation: Organisation, jan_filed: GSTReturn
    ) -> None:
        """The API consumer's lineage read: the detail serializer
        carries source_return_id, requested_at, revision_no."""
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the serializer lineage row",
        )
        data = GSTReturnDetailSerializer(f7).data
        assert str(data["source_return_id"]) == str(jan_filed.id)
        assert data["requested_at"] is not None
        assert data["revision_no"] == 1
