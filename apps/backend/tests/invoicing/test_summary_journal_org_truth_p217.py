"""P217 (the four 2026-12-15 audit reports' actionable code-level
residuals) — the invoicing-truth + settings-surface gate.

The five measured truths (each validated at source against the P216
tree, each named by >=2 of the four 2026-12-15 audit reports):

1. The DocumentSummaryView mis-statement (report 3's A3-M01, live
   evidence): ``total_outstanding`` summed ALL doc types with no
   credit-note netting and no AR/AP split; ``overdue_count`` counted
   credit notes. The P217 contract: AR/AP reported separately
   (``total_outstanding_ar``/``total_outstanding_ap``), the legacy
   field carries the AR netted figure, the CN never counts overdue.
2. The manual-journal guard over-block (A3-M02/LSG-M08): the seeded
   equity class (3000/3200, ``is_system``) was refused — the opening
   capital path. P217: 3000/3200 post; 2600 GST / 1200 AR control /
   3100 RE stay refused.
3. The blanket IntegrityError -> UEN mapping (A3-L03/LSG-L04): only
   ``organisation_uen_key`` maps to the UEN field error; other
   integrity failures surface the honest typed error.
4. The CN-against-DRAFT gap (A3-L01): the original must be
   post-approval.
5. The gst_dereg_date silent-unwritable settings surface (LSG-M02):
   the field lands on the GET + PATCH surface.

RED against the P216 tree by construction; the P208 pins are the
zero-regression controls.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone

from apps.journal.services import JournalService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

SUMMARY_PATH = "/api/v1/{org_id}/invoicing/documents/summary/"
SETTINGS_PATH = "/api/v1/{org_id}/settings/"


@pytest.fixture
def equity_accounts(test_organisation: Any) -> dict[str, Any]:
    """The seeded equity class the conftest chart omits: 3000 Share
    Capital + 3100 Retained Earnings + 3200 Current Year Earnings
    (is_system per the seed's own values)."""
    from apps.core.models import Account

    made: dict[str, Any] = {}
    for code, name, is_system in (
        ("3000", "Share Capital / Owner's Equity", True),
        ("3100", "Retained Earnings", True),
        ("3200", "Current Year Earnings", True),
    ):
        made[code] = Account.objects.create(
            org=test_organisation,
            code=code,
            name=name,
            account_type="EQUITY",
            is_system=is_system,
            is_control=False,
            is_active=True,
        )
    return made


@pytest.fixture
def all_accounts(
    test_accounts: dict[str, Any], equity_accounts: dict[str, Any]
) -> dict[str, Any]:
    merged = dict(test_accounts)
    merged.update(equity_accounts)
    return merged


@pytest.fixture
def mixed_documents(test_organisation: Any) -> dict[str, Any]:
    """The A3-M01 world: overdue APPROVED invoice 100.00, APPROVED CN
    20.00 against it, APPROVED purchase invoice 50.00, DRAFT 999.00.
    Expected: AR 80.00, AP 50.00, overdue_count 1."""
    from tests.conftest import create_test_contact, create_test_invoice

    contact = create_test_contact(test_organisation)
    yesterday = timezone.localdate() - timedelta(days=1)

    invoice = create_test_invoice(
        test_organisation, contact,
        document_type="SALES_INVOICE", document_number="INV-P217-001",
        status="APPROVED",
        issue_date=timezone.localdate() - timedelta(days=40), due_date=yesterday,
        total_incl=Decimal("100.0000"),
    )
    credit_note = create_test_invoice(
        test_organisation, contact,
        document_type="SALES_CREDIT_NOTE", document_number="CN-P217-002",
        status="APPROVED",
        issue_date=timezone.localdate() - timedelta(days=39), due_date=yesterday,
        total_incl=Decimal("20.0000"), related_document=invoice,
    )
    purchase = create_test_invoice(
        test_organisation, contact,
        document_type="PURCHASE_INVOICE", document_number="PUR-P217-003",
        status="APPROVED",
        issue_date=timezone.localdate() - timedelta(days=38), due_date=yesterday,
        total_incl=Decimal("50.0000"),
    )
    draft = create_test_invoice(
        test_organisation, contact,
        document_type="SALES_INVOICE", document_number="DRAFT-P217-004",
        status="DRAFT", due_date=yesterday, total_incl=Decimal("999.0000"),
    )
    return {"invoice": invoice, "credit_note": credit_note,
            "purchase": purchase, "draft": draft}


class TestTheSummarySplitP217:
    def _get(self, auth_client: Any, org: Any) -> dict[str, Any]:
        response = auth_client.get(SUMMARY_PATH.format(org_id=org.id))
        assert response.status_code == 200, response.data
        return dict(response.data)

    def test_the_ar_figure_nets_the_credit_note(
        self, auth_client: Any, test_organisation: Any, mixed_documents: Any
    ) -> None:
        body = self._get(auth_client, test_organisation)
        assert Decimal(body["total_outstanding_ar"]) == Decimal("80.00"), (
            f"the AR figure must net the CN — got {body.get('total_outstanding_ar')!r}")

    def test_the_ap_figure_reports_payables_separately(
        self, auth_client: Any, test_organisation: Any, mixed_documents: Any
    ) -> None:
        body = self._get(auth_client, test_organisation)
        assert Decimal(body["total_outstanding_ap"]) == Decimal("50.00"), (
            f"the AP figure must report payables separately — got "
            f"{body.get('total_outstanding_ap')!r}")

    def test_the_legacy_field_carries_the_ar_figure(
        self, auth_client: Any, test_organisation: Any, mixed_documents: Any
    ) -> None:
        body = self._get(auth_client, test_organisation)
        assert Decimal(body["total_outstanding"]) == Decimal("80.00"), (
            f"the legacy field is the AR figure — got "
            f"{body.get('total_outstanding')!r}")

    def test_a_credit_note_is_never_overdue(
        self, auth_client: Any, test_organisation: Any, mixed_documents: Any
    ) -> None:
        body = self._get(auth_client, test_organisation)
        assert body["overdue_count"] == 1, (
            f"a credit note is never overdue — got {body['overdue_count']}")


def _lines(*pairs: Any) -> list[dict[str, Any]]:
    return [
        {"account_id": str(account.id),
         "description": f"line {account.code}",
         "debit": str(debit), "credit": str(credit)}
        for account, debit, credit in pairs
    ]


def _entry(
    org: Any, period: Any, user: Any, accounts: dict[str, Any],
    pairs: list[Any],
) -> Any:
    return JournalService.create_entry(
        org_id=org.id,
        entry_date=date(2024, 1, 15),
        source_type="MANUAL",
        narration="P217 entry",
        lines=_lines(*pairs),
        fiscal_period_id=period.id,
        user_id=user.id,
    )


class TestTheOpeningCapitalPathP217:
    def test_the_share_capital_opening_entry_posts(
        self, test_organisation: Any, test_fiscal_period: Any,
        test_user: Any, all_accounts: dict[str, Any],
    ) -> None:
        """RED today: DR 6100 / CR 3000 Share Capital posts — the
        first-day capital injection is the sanctioned manual path."""
        entry = _entry(
            test_organisation, test_fiscal_period, test_user, all_accounts,
            [(all_accounts["6100"], Decimal("10.00"), Decimal("0")),
             (all_accounts["3000"], Decimal("0"), Decimal("10.00"))],
        )
        assert entry.source_type == "MANUAL"
        assert entry.lines.count() == 2

    def test_the_current_year_earnings_class_posts(
        self, test_organisation: Any, test_fiscal_period: Any,
        test_user: Any, all_accounts: dict[str, Any],
    ) -> None:
        entry = _entry(
            test_organisation, test_fiscal_period, test_user, all_accounts,
            [(all_accounts["6100"], Decimal("10.00"), Decimal("0")),
             (all_accounts["3200"], Decimal("0"), Decimal("10.00"))],
        )
        assert entry.lines.count() == 2

    def test_the_gst_control_still_refuses(
        self, test_organisation: Any, test_fiscal_period: Any,
        test_user: Any, all_accounts: dict[str, Any],
    ) -> None:
        """GREEN pin (P208): MANUAL CR to 2600 GST Output refuses."""
        with pytest.raises(ValidationError) as excinfo:
            _entry(
                test_organisation, test_fiscal_period, test_user,
                all_accounts,
                [(all_accounts["6100"], Decimal("10.00"), Decimal("0")),
                 (all_accounts["2600"], Decimal("0"), Decimal("10.00"))],
            )
        assert excinfo.value.code == "system_control_account"

    def test_the_ar_control_still_refuses(
        self, test_organisation: Any, test_fiscal_period: Any,
        test_user: Any, all_accounts: dict[str, Any],
    ) -> None:
        with pytest.raises(ValidationError) as excinfo:
            _entry(
                test_organisation, test_fiscal_period, test_user,
                all_accounts,
                [(all_accounts["1200"], Decimal("100.00"), Decimal("0")),
                 (all_accounts["4000"], Decimal("0"), Decimal("100.00"))],
            )
        assert excinfo.value.code == "system_control_account"

    def test_the_retained_earnings_class_still_refuses(
        self, test_organisation: Any, test_fiscal_period: Any,
        test_user: Any, all_accounts: dict[str, Any],
    ) -> None:
        with pytest.raises(ValidationError) as excinfo:
            _entry(
                test_organisation, test_fiscal_period, test_user,
                all_accounts,
                [(all_accounts["6100"], Decimal("10.00"), Decimal("0")),
                 (all_accounts["3100"], Decimal("0"), Decimal("10.00"))],
            )
        assert excinfo.value.code == "system_control_account"


class TestTheIntegrityMappingP217:
    def test_the_uen_collision_surfaces_the_field_error(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        """GREEN pin: the UEN unique collision surfaces the field error."""
        response = auth_client.post(
            "/api/v1/organisations/",
            {"name": "P217 Collide", "uen": test_organisation.uen,
             "entity_type": "PRIVATE_LIMITED", "gst_registered": False},
            format="json",
        )
        assert response.status_code == 400, response.data
        assert "uen" in str(response.data)

    def test_a_non_uen_constraint_surfaces_the_typed_error(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """RED today: a CHECK violation reaching the ORM (entity_type
        garbage through the service seam) is NOT the UEN duplicate —
        the honest typed error carries the constraint's own name."""
        from django.db import IntegrityError

        from apps.core.services import organisation_service

        with pytest.raises((ValidationError, IntegrityError)) as excinfo:
            organisation_service.create_organisation(
                test_user,
                name="P217 CHK", uen=None,
                entity_type="NOT_A_REAL_TYPE",
                gst_registered=False, fy_start_month=0,
                base_currency="SGD",
            )
        message = str(excinfo.value)
        assert "An organisation with this UEN already exists" not in message, (
            "a CHECK violation must never be reported as the UEN duplicate"
        )


class TestTheCreditNoteOriginalP217:
    def test_a_cn_against_a_draft_original_refuses(
        self, test_organisation: Any
    ) -> None:
        """RED today: the original must be post-approval (A3-L01)."""
        from apps.invoicing.services import DocumentService
        from tests.conftest import create_test_contact, create_test_invoice

        contact = create_test_contact(test_organisation)
        draft = create_test_invoice(
            test_organisation, contact,
            document_type="SALES_INVOICE", document_number="DRAFT-P217DRX",
            status="DRAFT", total_incl=Decimal("100.0000"),
        )
        with pytest.raises(ValidationError) as excinfo:
            DocumentService.create_document(
                org_id=test_organisation.id,
                document_type="SALES_CREDIT_NOTE",
                contact_id=contact.id,
                issue_date=timezone.localdate(),
                due_date=timezone.localdate() + timedelta(days=30),
                lines=[],
                related_document_id=draft.id,
            )
        assert "unapproved" in str(excinfo.value).lower()

    def test_a_cn_against_an_approved_original_still_issues(
        self, test_organisation: Any
    ) -> None:
        from apps.invoicing.services import DocumentService
        from tests.conftest import create_test_contact, create_test_invoice

        contact = create_test_contact(test_organisation)
        approved = create_test_invoice(
            test_organisation, contact,
            document_type="SALES_INVOICE", document_number="INV-P217-OK",
            status="APPROVED", total_incl=Decimal("100.0000"),
        )
        note = DocumentService.create_document(
            org_id=test_organisation.id,
            document_type="SALES_CREDIT_NOTE",
            contact_id=contact.id,
            issue_date=timezone.localdate(),
            due_date=timezone.localdate() + timedelta(days=30),
            lines=[],
            related_document_id=approved.id,
        )
        assert note.related_document_id == approved.id


class TestTheDeregistrationSurfaceP217:
    def test_the_get_envelope_carries_the_field(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        response = auth_client.get(
            SETTINGS_PATH.format(org_id=test_organisation.id))
        assert response.status_code == 200, response.data
        assert "gst_dereg_date" in dict(response.data), (
            "the settings GET must carry gst_dereg_date — the F8 "
            "creation's own error text points here")

    def test_the_patch_persists_the_field(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        response = auth_client.patch(
            SETTINGS_PATH.format(org_id=test_organisation.id),
            {"gst_dereg_date": "2026-09-30"}, format="json",
        )
        assert response.status_code == 200, response.data
        data = dict(response.data)
        assert "gst_dereg_date" in data.get("updated_fields", []), (
            f"the dereg date must be named in updated_fields — got "
            f"{data.get('updated_fields')!r}")
        test_organisation.refresh_from_db()
        assert str(test_organisation.gst_dereg_date) == "2026-09-30"

    def test_the_patch_requires_gst_registration(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        from apps.core.models import Organisation

        org = test_organisation
        Organisation.objects.filter(id=org.id).update(
            gst_registered=False, gst_reg_number="", gst_reg_date=None)
        response = auth_client.patch(
            SETTINGS_PATH.format(org_id=org.id),
            {"gst_dereg_date": "2026-09-30"}, format="json",
        )
        assert response.status_code == 400, response.data
        assert "gst_dereg_date" in str(response.data), (
            f"the refusal must be the typed field error — got {response.data!r}")
