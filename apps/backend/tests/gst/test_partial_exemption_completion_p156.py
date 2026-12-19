"""P156 / Leg A — the partial-exemption basis completion (audit 1's M-09
(a)(b)(c)): the regulation-33 numerator split, the Regulation 35 Test, and
the reg 29(3) incidental deduction.

The 2026-12-09 independent audit (finding M-09, Medium, Verified): the
standard-method apportionment is a subset of IRAS's rules — the seed
already splits ``ES33``/``ESN33`` (staged at P123) but the compute sums
them into one exempt figure; no Regulation 35 test exists; no
incidental-exempt deduction; the longer-period adjustment is a comment.

The statutory basis, re-verified against the PRIMARY source this session
(IRAS e-Tax Guide "GST: Partial Exemption and Input Tax Recovery",
Ninth Edition, published 30 Jan 2026):

- **para 7.1(d)(i)** — a non-reg-34 business that SATISFIES the
  Regulation 35 Test apportions residual input tax by (Value of taxable
  supplies + Value of regulation 33 exempt supplies) / Value of total
  supplies;
- **para 6.2** — the Regulation 35 Test is satisfied when the value of
  NON-regulation 33 exempt supplies does not exceed 5% of the total
  value of all taxable + exempt supplies (reg-33 and non-reg-33) made
  in the period (fn 4: the CA/RC/OVR-marketplace exclusion rides the
  taxable side — the P145 basis);
- **formula note N2/N3** — exempt supplies the operator self-assesses
  as incidental under regulation 29(3) (para 9.1's conditions; para
  9.3: SELF-ASSESSED) are deducted from the DENOMINATOR, never the
  numerator; regulation 33 exempt supplies are NOT deducted from the
  denominator (they already ride the numerator in the satisfied
  branch);
- **para 7.1(d)(ii)** — when the Regulation 35 Test fails, the
  numerator is the taxable supplies alone;
- **para 8.2** — every period's apportionment is PROVISIONAL until the
  longer-period adjustment (this suite pins the label; Leg B's suite
  pins the LPA proposal itself).

This suite pins the completed basis end to end (schema rung v1.2.42,
COLUMN-ONLY — the census UNCHANGED at 39/129/34):

- the ES33/ESN33 aggregation split (Box 3 keeps ALL exempt supplies —
  the F5 box rule; the reg-33 figure rides its own column);
- the reg-35 boundary matrix and the two formula branches (the
  guide's own shape: taxable 100,000 + reg-33 10,000 + non-reg-33
  3,000 → the 97% branch; the failed branch omits the reg-33);
- the reg 29(3) declaration endpoint + its typed refusals + the audit
  row (the DB trigger ``trg_audit_gst_return``);
- the serializer's honest computed-basis disclosure + the provisional
  label;
- the seed rung pins (the ES33 system row carries the flag; the
  columns exist; the schema file carries the v1.2.42 rung).
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import AuditEventLog, GSTReturn, InvoiceLine, TaxCode
from apps.gst.services import GSTReturnService
from tests.conftest import create_test_contact, create_test_invoice
from tests.gst.test_rc_apportionment_p120 import (
    _draft_return,
    _purchase,
    _sale,
)

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, AppUser, Organisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _schema_sql() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


def _hex() -> str:
    return uuid.uuid4().hex[:6]


def _mirror_code(org, code: str, **kwargs) -> TaxCode:
    """The org-scoped mirror — created THE CATALOGUE'S OWN SHAPE (the
    P120 ``_rs_code`` doctrine: copy the seeded system row, so the suite
    exercises the seeded flags — including the new is_reg33_exempt —
    not hand-set ones)."""
    system = (
        TaxCode.objects.filter(org=None, code=code)
        .order_by("-effective_from")
        .first()
    )
    assert system is not None, (
        f"the system catalogue must carry the {code} template row "
        "(database_schema.sql's seed — orgs adopt it from there)"
    )
    return TaxCode.objects.create(
        org=org,
        code=code,
        name=system.name,
        description=system.description,
        rate=system.rate,
        is_gst_charged=system.is_gst_charged,
        is_input=system.is_input,
        is_output=system.is_output,
        is_claimable=system.is_claimable,
        is_reverse_charge=system.is_reverse_charge,
        is_residual_input_tax=system.is_residual_input_tax,
        is_reg33_exempt=system.is_reg33_exempt,
        f5_supply_box=system.f5_supply_box,
        f5_purchase_box=system.f5_purchase_box,
        f5_tax_box=system.f5_tax_box,
        is_active=True,
        effective_from=date(2024, 1, 1),
        **kwargs,
    )


def _residual_pool(org, contact, account, gst) -> None:
    """A TX-RE purchase — the residual pool the apportionment splits."""
    _purchase(org, contact, _mirror_code(org, "TX-RE"), account,
              Decimal("10000.00"), gst)


# ---------------------------------------------------------------------------
# the aggregation split (Box 3 keeps every exempt supply; the reg-33
# figure rides its own column)
# ---------------------------------------------------------------------------


class TestTheAggregationSplitP156:
    def test_an_es33_sale_feeds_exempt_reg33_and_box3(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """SR 100,000 + ES33 10,000 + ES 3,000: Box 3 carries ALL
        13,000 (the F5 box rule) and the reg-33 column carries the
        10,000 ES33 portion — the split the P123 seed staged and the
        compute finally consumes."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("100000.00"), Decimal("9000.00"))
        _sale(org, contact, _mirror_code(org, "ES33"), test_accounts["4000"],
              Decimal("10000.00"), Decimal("0.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("3000.00"), Decimal("0.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.box3_exempt_supplies == Decimal("13000.00"), (
            "Box 3 keeps every exempt supply (the F5 box rule) — got "
            f"{computed.box3_exempt_supplies}"
        )
        assert computed.exempt_reg33_supplies == Decimal("10000.00"), (
            "the reg-33 column carries the ES33 portion — got "
            f"{computed.exempt_reg33_supplies}"
        )

    def test_an_es33_credit_note_nets_the_reg33_figure(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """ES33 10,000 netted by an ES33 credit note 2,000 → both Box 3
        and the reg-33 column land at 8,000 (the query's sign column
        nets both aggregates identically — the P40 credit-note
        fixture shape, positive amounts + the type carries the sign)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        es33 = _mirror_code(org, "ES33")
        _sale(org, contact, es33, test_accounts["4000"],
              Decimal("10000.00"), Decimal("0.00"))
        cn = create_test_invoice(
            org,
            contact,
            document_type="SALES_CREDIT_NOTE",
            issue_date=date(2024, 1, 20),
            due_date=date(2024, 2, 20),
            status="APPROVED",
            total_excl=Decimal("2000.00"),
            gst_total=Decimal("0.00"),
            total_incl=Decimal("2000.00"),
            document_number=f"CN-P156-{_hex()}",
            currency="SGD",
        )
        InvoiceLine.objects.create(
            org=org,
            document=cn,
            line_number=1,
            description="P156 ES33 credit note",
            account=test_accounts["4000"],
            quantity=Decimal("1"),
            unit_price=Decimal("2000.00"),
            tax_code=es33,
            tax_rate=Decimal("0.00"),
            line_amount=Decimal("2000.00"),
            gst_amount=Decimal("0.00"),
            total_amount=Decimal("2000.00"),
            base_line_amount=Decimal("2000.00"),
            base_gst_amount=Decimal("0.00"),
        )
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.box3_exempt_supplies == Decimal("8000.00")
        assert computed.exempt_reg33_supplies == Decimal("8000.00")

    def test_esn33_supplies_do_not_feed_exempt_reg33(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """ESN33 10,000 is exempt but NOT regulation 33: Box 3 carries
        it, the reg-33 column stays at zero (the P123 split's whole
        point)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("90000.00"), Decimal("8100.00"))
        _sale(org, contact, _mirror_code(org, "ESN33"), test_accounts["4000"],
              Decimal("10000.00"), Decimal("0.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.box3_exempt_supplies == Decimal("10000.00")
        assert computed.exempt_reg33_supplies == Decimal("0.00")


# ---------------------------------------------------------------------------
# the Regulation 35 Test + the two formula branches (paras 6.2, 7.1(d))
# ---------------------------------------------------------------------------


class TestTheReg35BranchP156:
    def test_reg35_passes_at_the_exactly_five_pct_boundary(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The guide's own "does not exceed" boundary: non-reg-33
        exempt 5,000 on a total of 100,000 (exactly 5.00%) SATISFIES
        the Regulation 35 Test — and with no reg-33 supplies the ratio
        is identical under both branches (the zero-regression
        property)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("95000.00"), Decimal("8550.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("5000.00"), Decimal("0.00"))
        _residual_pool(org, contact, test_accounts["5000"], Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.reg35_test_satisfied is True, (
            "5,000 of non-reg-33 exempt on 100,000 total is EXACTLY 5% — "
            "'does not exceed' satisfies the Regulation 35 Test"
        )
        assert computed.apportionment_rate == 95, (
            "no reg-33 supplies: the ratio is identical under both "
            f"branches — got {computed.apportionment_rate}"
        )

    def test_reg35_fails_above_the_boundary_and_omits_reg33(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """SR 95,000 + ES33 10,000 + ES 6,000: the non-reg-33 6,000
        exceeds 5% of 111,000 (= 5,550) → the Test FAILS → para
        7.1(d)(ii): the numerator is the taxable supplies ALONE —
        95,000/111,000 = 85.59% → 86%, never the satisfied-branch
        105,000/111,000 = 95%."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("95000.00"), Decimal("8550.00"))
        _sale(org, contact, _mirror_code(org, "ES33"), test_accounts["4000"],
              Decimal("10000.00"), Decimal("0.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("6000.00"), Decimal("0.00"))
        _residual_pool(org, contact, test_accounts["5000"], Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.reg35_test_satisfied is False
        assert computed.apportionment_rate == 86, (
            "the FAILED branch omits the reg-33 value from the numerator "
            "(para 7.1(d)(ii)): 95,000/111,000 → 86% — got "
            f"{computed.apportionment_rate}"
        )

    def test_reg35_satisfied_counts_reg33_in_the_numerator(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The guide's own shape (para 7.1(d)(i) + note N2): SR 100,000
        + ES33 10,000 + ES 3,000 → the non-reg-33 3,000 is under 5% of
        113,000 (= 5,650) → the Test passes → the numerator = 100,000 +
        10,000 = 110,000 over the denominator 113,000 (the reg-33 rides
        the numerator AND stays in the denominator — N2's "do not
        deduct regulation 33") → 97.35% → the WHOLE percent 97."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("100000.00"), Decimal("9000.00"))
        _sale(org, contact, _mirror_code(org, "ES33"), test_accounts["4000"],
              Decimal("10000.00"), Decimal("0.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("3000.00"), Decimal("0.00"))
        _residual_pool(org, contact, test_accounts["5000"], Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.reg35_test_satisfied is True
        assert computed.apportionment_rate == 97, (
            "the SATISFIED branch adds the reg-33 value to the numerator "
            "(para 7.1(d)(i)): (100,000 + 10,000)/113,000 → 97%, and N2 "
            "keeps the reg-33 in the denominator (a wrongful deduction "
            f"would push the rate above 100) — got {computed.apportionment_rate}"
        )
        assert computed.box7_input_tax_claimable == Decimal("436.50"), (
            "97% of the 450 residual pool — got "
            f"{computed.box7_input_tax_claimable}"
        )


# ---------------------------------------------------------------------------
# the reg 29(3) incidental deduction (notes N2/N3 — the DENOMINATOR only)
# ---------------------------------------------------------------------------


class TestTheIncidentalDeductionP156:
    def test_a_declared_incidental_value_deducts_from_the_denominator(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """SR 80,000 + ES 20,000 (the Test fails: 20,000 > 5,000):
        declaring 5,000 as reg 29(3) incidental deducts it from the
        DENOMINATOR (note N3) → 80,000/95,000 = 84.21% → 84%, up from
        the undedicated 80%."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("80000.00"), Decimal("7200.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("20000.00"), Decimal("0.00"))
        _residual_pool(org, contact, test_accounts["5000"], Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.apportionment_rate == 80, (
            "undecorated: 80,000/100,000 → 80% — got "
            f"{computed.apportionment_rate}"
        )
        GSTReturnService.declare_incidental_exempt(
            org_id=org.id,
            return_id=ret.id,
            value=Decimal("5000.00"),
            reason="Interest income from an inter-company loan, no "
                   "dedicated staff (para 9.2(b)).",
            actor_id=None,
        )
        recomputed = GSTReturnService.generate_f5(
            org_id=org.id, return_id=ret.id, force_recalculate=True
        )
        assert recomputed.exempt_incidental_supplies == Decimal("5000.00")
        assert recomputed.apportionment_rate == 84, (
            "the declared incidental value leaves the DENOMINATOR (note "
            f"N3): 80,000/95,000 → 84% — got {recomputed.apportionment_rate}"
        )

    def test_a_zero_declaration_clears_and_is_the_identity(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """value = 0 is the idempotent clear: the declaration column
        returns to zero and the recompute lands back at the undecorated
        ratio."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("80000.00"), Decimal("7200.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("20000.00"), Decimal("0.00"))
        ret = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        GSTReturnService.declare_incidental_exempt(
            org_id=org.id, return_id=ret.id, value=Decimal("0"),
            reason="clearing the declaration — the loan was repaid",
            actor_id=None,
        )
        cleared = GSTReturn.objects.get(id=ret.id)
        assert cleared.exempt_incidental_supplies == Decimal("0")
        recomputed = GSTReturnService.generate_f5(
            org_id=org.id, return_id=ret.id, force_recalculate=True
        )
        assert recomputed.apportionment_rate == 80


# ---------------------------------------------------------------------------
# the declaration endpoint (the P152 DNC-record template + the
# override-reason convention)
# ---------------------------------------------------------------------------


def _viewer_client(api_client, test_organisation):
    """A member whose role carries NO can_file_gst — minted through the
    real login seam (the conftest auth_client doctrine)."""
    from apps.core.models import AppUser, Role, UserOrganisation
    from apps.core.services.auth_service import generate_tokens

    viewer = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p156-viewer-{_hex()}@example.com",
        full_name="P156 Viewer",
        is_active=True,
    )
    role = Role.objects.create(
        org=test_organisation,
        name="P156 Viewer",
        description="No filing rights",
        can_view_reports=True,
    )
    UserOrganisation.objects.create(
        user=viewer,
        org=test_organisation,
        role=role,
        is_default=False,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    tokens = generate_tokens(viewer)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return api_client


class TestTheDeclarationEndpointP156:
    def test_the_declaration_writes_and_lands_the_audit_row(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """POST /gst/returns/{id}/incidental-exempt/ — the CanFileGST
        surface; the DB trigger ``trg_audit_gst_return`` lands the
        evidence row on the UPDATE."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("80000.00"), Decimal("7200.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("20000.00"), Decimal("0.00"))
        ret = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        before = AuditEventLog.objects.filter(
            entity_schema="gst", entity_table="return"
        ).count()
        response = auth_client.post(
            f"/api/v1/{org.id}/gst/returns/{ret.id}/incidental-exempt/",
            data={"value": "5000.00",
                  "reason": "Interest income from an inter-company "
                            "loan, no dedicated staff."},
            format="json",
        )
        assert response.status_code in (200, 201), response.content
        gst_return = GSTReturn.objects.get(id=ret.id)
        assert gst_return.exempt_incidental_supplies == Decimal("5000.00")
        after = AuditEventLog.objects.filter(
            entity_schema="gst", entity_table="return"
        ).count()
        assert after > before, (
            "the declaration's UPDATE must land the audit row via "
            "trg_audit_gst_return"
        )

    def test_a_value_above_box3_is_refused_with_the_typed_code(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The declared value cannot exceed the period's exempt supplies
        — the typed ``incidental_exceeds_exempt`` refusal (the P154
        refusal class: the code + the remedy in the message)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("80000.00"), Decimal("7200.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("20000.00"), Decimal("0.00"))
        ret = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        response = auth_client.post(
            f"/api/v1/{org.id}/gst/returns/{ret.id}/incidental-exempt/",
            data={"value": "20000.01",
                  "reason": "this exceeds the exempt supplies"},
            format="json",
        )
        assert response.status_code == 400, response.content
        assert response.data["error"]["code"] == "incidental_exceeds_exempt"

    def test_a_declaration_on_a_zero_exempt_return_is_refused(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """Nothing to deduct: a period with no exempt supplies refuses
        the declaration with the same typed code."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("1000.00"), Decimal("90.00"))
        ret = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        response = auth_client.post(
            f"/api/v1/{org.id}/gst/returns/{ret.id}/incidental-exempt/",
            data={"value": "10.00", "reason": "there is nothing to deduct"},
            format="json",
        )
        assert response.status_code == 400, response.content
        assert response.data["error"]["code"] == "incidental_exceeds_exempt"

    def test_a_declaration_on_the_filed_record_is_refused(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_user: AppUser,
    ) -> None:
        """The statutory record is immutable — a FILED return refuses
        the declaration with the typed ``return_filed_immutable``."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("80000.00"), Decimal("7200.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("20000.00"), Decimal("0.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        # P208 (F-06): the computed return carries a nonzero
        # box13_gl_variance (the fixture's GL-vs-document divergence)
        # — the filing rides the REVIEWED attestation (the variance
        # gate's own doctrine), then the FILED record refuses the
        # declaration (this test's own intent).
        GSTReturnService.review_return(
            org_id=org.id, return_id=computed.id, reviewed_by_id=test_user.id
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=computed.id,
            filed_by_id=test_user.id,
            filing_reference="P156-REF-001",
        )
        response = auth_client.post(
            f"/api/v1/{org.id}/gst/returns/{filed.id}/incidental-exempt/",
            data={"value": "100.00", "reason": "filed periods are immutable"},
            format="json",
        )
        assert response.status_code == 400, response.content
        assert response.data["error"]["code"] == "return_filed_immutable"

    def test_the_declaration_requires_the_filing_role(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """A member whose role carries no can_file_gst is refused
        (CanFileGST — the GST-surface convention)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("80000.00"), Decimal("7200.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("20000.00"), Decimal("0.00"))
        ret = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        client = _viewer_client(api_client, org)
        response = client.post(
            f"/api/v1/{org.id}/gst/returns/{ret.id}/incidental-exempt/",
            data={"value": "100.00", "reason": "no filing rights to declare"},
            format="json",
        )
        assert response.status_code == 403, response.content

    def test_the_declaration_refuses_the_org_outsider(
        self, api_client: APIClient, test_organisation: Organisation
    ) -> None:
        """The org-scoped surface is member-only (IsOrgMember)."""
        response = api_client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/"
            f"{uuid.uuid4()}/incidental-exempt/",
            data={"value": "100.00", "reason": "the outsider is refused"},
            format="json",
        )
        assert response.status_code in (401, 403)


# ---------------------------------------------------------------------------
# the SQL twin parity (two truths, one basis — the P109 §6 pattern)
# ---------------------------------------------------------------------------


class TestSqlTwinParityP156:
    def _guide_shape_fixture(self, org, test_accounts, sr_code, es_code):
        """The guide's own shape: SR 100,000 + ES33 10,000 + ES 3,000 +
        a TX-RE residual purchase 10,000 (GST 450). The SR/ES codes
        ride the conftest's own org rows; ES33/TX-RE mirror the
        seeded system rows (not in the conftest catalogue)."""
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, sr_code, test_accounts["4000"],
              Decimal("100000.00"), Decimal("9000.00"))
        _sale(org, contact, _mirror_code(org, "ES33"), test_accounts["4000"],
              Decimal("10000.00"), Decimal("0.00"))
        _sale(org, contact, es_code, test_accounts["4000"],
              Decimal("3000.00"), Decimal("0.00"))
        _purchase(org, contact, _mirror_code(org, "TX-RE"), test_accounts["5000"],
                  Decimal("10000.00"), Decimal("450.00"))
        return contact

    def test_the_twin_applies_the_reg33_numerator_and_the_reg35_flag(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The twin mirrors the completed basis: the returned row carries
        the reg-33 split (10,000), the satisfied Regulation 35 flag,
        and the SAME 97% / 436.50 figures the Python truth computes
        (the two-truths doctrine — the pre-P156 twin always fed the
        taxable-only numerator)."""
        from django.db import connection

        org = test_organisation
        self._guide_shape_fixture(
            org, test_accounts, test_tax_codes["SR"], test_tax_codes["ES"]
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(org.id), "2024-01-01", "2024-01-31"],
            )
            return_id = cursor.fetchone()[0]
        row = GSTReturn.objects.get(id=return_id)
        assert row.exempt_reg33_supplies == Decimal("10000.0000")
        assert row.reg35_test_satisfied is True
        assert row.apportionment_rate == 97, (
            "the twin's numerator adds the reg-33 value (para 7.1(d)(i)) — "
            f"got {row.apportionment_rate}"
        )
        assert row.apportioned_input_tax == Decimal("436.50")
        assert row.box7_input_tax_claimable == Decimal("436.5000")

    def test_the_twin_honors_the_incidental_param(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The p_incidental_exempt param mirrors the Python's stored
        declaration: the same shape with a declared 1,000 lands at the
        98% / 441.00 figures the Python recompute produces (the
        denominator deduction, N2/N3)."""
        from django.db import connection

        org = test_organisation
        self._guide_shape_fixture(
            org, test_accounts, test_tax_codes["SR"], test_tax_codes["ES"]
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s, %s)",
                [str(org.id), "2024-01-01", "2024-01-31", "1000.00"],
            )
            return_id = cursor.fetchone()[0]
        row = GSTReturn.objects.get(id=return_id)
        assert row.exempt_incidental_supplies == Decimal("1000.0000")
        assert row.apportionment_rate == 98, (
            "110,000/112,000 → 98% — the declared value leaves the "
            f"denominator — got {row.apportionment_rate}"
        )
        assert row.apportioned_input_tax == Decimal("441.00")


# ---------------------------------------------------------------------------
# the disclosure (the honest computed basis + the provisional label)
# ---------------------------------------------------------------------------


class TestTheDisclosureP156:
    def test_the_serializer_discloses_the_computed_basis_and_the_label(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The workings block must disclose the basis ACTUALLY used —
        the numerator/denominator per the branch — plus the reg-33
        split, the Reg-35 verdict, and para 8.2's PROVISIONAL label
        (the pre-P156 block disclosed raw box sums that never matched
        the computed basis)."""
        from apps.gst.serializers import GSTReturnDetailSerializer

        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("100000.00"), Decimal("9000.00"))
        _sale(org, contact, _mirror_code(org, "ES33"), test_accounts["4000"],
              Decimal("10000.00"), Decimal("0.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("3000.00"), Decimal("0.00"))
        _residual_pool(org, contact, test_accounts["5000"], Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        block = GSTReturnDetailSerializer(computed).data["apportionment"]
        assert Decimal(block["numerator_used"]) == Decimal("110000.00"), (
            "the disclosed numerator is the SATISFIED branch's "
            f"taxable + reg-33 basis — got {block.get('numerator_used')}"
        )
        assert Decimal(block["denominator_used"]) == Decimal("113000.00")
        assert Decimal(block["exempt_reg33_supplies"]) == Decimal("10000.00")
        assert Decimal(block["exempt_non_reg33_supplies"]) == Decimal("3000.00")
        assert block["reg35_test_satisfied"] is True
        assert block["provisional"] is True, (
            "para 8.2: the quarterly claim is only provisionally allowed — "
            "the workings must carry the label"
        )


# ---------------------------------------------------------------------------
# the seed rung pins (the v1.2.42 COLUMN-ONLY rung; the census UNCHANGED)
# ---------------------------------------------------------------------------


class TestTheSchemaRungP156:
    def test_the_es33_system_row_carries_the_reg33_flag(self) -> None:
        """The idempotent seed UPDATE: the system catalogue's ES33 row
        carries is_reg33_exempt = TRUE (ES and ESN33 stay FALSE — the
        org mirrors copy it at adoption)."""
        es33 = (
            TaxCode.objects.filter(org=None, code="ES33")
            .order_by("-effective_from")
            .first()
        )
        assert es33 is not None, "the P123 seed must carry the ES33 row"
        assert es33.is_reg33_exempt is True
        es = (
            TaxCode.objects.filter(org=None, code="ES")
            .order_by("-effective_from")
            .first()
        )
        assert es is not None and es.is_reg33_exempt is False
        esn33 = (
            TaxCode.objects.filter(org=None, code="ESN33")
            .order_by("-effective_from")
            .first()
        )
        assert esn33 is not None and esn33.is_reg33_exempt is False

    def test_the_new_columns_exist_on_the_live_test_db(self) -> None:
        """The v1.2.42 COLUMN-ONLY rung lands the three return columns
        + the tax-code flag (the census UNCHANGED at 39/129/34)."""
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'gst' AND table_name = 'return' "
                "AND column_name IN ('exempt_reg33_supplies', "
                "'exempt_incidental_supplies', 'reg35_test_satisfied');"
            )
            landed = {row[0] for row in cursor.fetchall()}
        assert landed == {
            "exempt_reg33_supplies",
            "exempt_incidental_supplies",
            "reg35_test_satisfied",
        }
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'gst' AND table_name = 'tax_code' "
                "AND column_name = 'is_reg33_exempt';"
            )
            assert cursor.fetchone() is not None

    def test_the_schema_file_carries_the_v1242_rung(self) -> None:
        """The rung text: the column-only ALTERs + the idempotent seed
        UPDATE + the census-preservation note + the changelog row."""
        sql = _schema_sql()
        assert "v1.2.42" in sql, "the schema file must carry the rung"
        assert "is_reg33_exempt" in sql
        assert "exempt_reg33_supplies" in sql
        assert "exempt_incidental_supplies" in sql
        assert "reg35_test_satisfied" in sql
        assert "ADD COLUMN IF NOT EXISTS is_reg33_exempt" in sql
