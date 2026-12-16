"""P228 / Leg A — the twin's RC dead-term removal gate (W3, this
session's own find): the last member of the V3 dead-code class the
P227 sweep missed.

The finding (confirmed at source): ``(v_box1 - v_rc_value)`` appears
5× in ``gst.compute_f5_return``'s partial-exemption apportionment
block while ``v_rc_value`` is still its ``:= 0`` initializer (its
only assignment is the SELECT INTO later in the body; RC joins Box 1
afterwards). The terms are DEAD — the result is correct today only
by symmetric staleness (v_box1 is also pre-RC there, so the
expression equals the RC-excluded basis the Python truth computes),
but a future edit that moves only ONE of the two RC statements
silently double-excludes or double-includes RC.

The fix (schema rung v1.2.71): the dead ``- v_rc_value`` terms are
REMOVED (numerically identity-preserving — the terms are always 0 at
that point) and a lesson comment pins the ordering invariant (RC
joins Box 1 AFTER the apportionment reads its pre-RC value). The
p148 ``test_the_apportionment_basis_excludes_the_rc_value`` row is
the behavioral regression guard (rate 50 holds); this module pins
the source truth and the ordering.
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    GSTReturn,
    InvoiceDocument,
    InvoiceLine,
    Organisation,
    TaxCode,
)
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

SCHEMA = Path("database_schema.sql")


def _hex() -> str:
    return uuid4().hex[:8]


def _line(
    org: Organisation,
    doc: InvoiceDocument,
    tax_code: TaxCode,
    account: Account,
    amount: Decimal,
    gst: Decimal,
) -> InvoiceLine:
    return InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description="P228 line",
        account=account,
        quantity=Decimal("1"),
        unit_price=amount,
        tax_code=tax_code,
        tax_rate=tax_code.rate if tax_code.rate is not None else Decimal("0"),
        line_amount=amount,
        gst_amount=gst,
        total_amount=amount + gst,
        base_line_amount=amount,
        base_gst_amount=gst,
    )


def _sale(
    org: Organisation,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    gst: Decimal,
    # P235: the typed shape (the tests-tree mypy slice — the
    # post_invoice pass-through)
    user_id: UUID | None = None,
) -> InvoiceDocument:
    doc = create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 15),
        due_date=date(2024, 2, 15),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"INV-P228-{_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    from apps.journal.services import JournalService  # noqa: PLC0415

    JournalService.post_invoice(org.id, doc, user_id=user_id)
    return doc


def _purchase(
    org: Organisation,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    gst: Decimal,
) -> InvoiceDocument:
    doc = create_test_invoice(
        org,
        contact,
        document_type="PURCHASE_INVOICE",
        issue_date=date(2024, 1, 10),
        due_date=date(2024, 2, 10),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"PUR-P228-{_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _twin_body() -> str:
    sql = SCHEMA.read_text(encoding="utf-8")
    m = re.search(
        r"CREATE OR REPLACE FUNCTION gst\.compute_f5_return.*?\$\$ LANGUAGE",
        sql,
        re.DOTALL,
    )
    assert m is not None, "the twin function ships in the schema"
    return m.group(0)


class TestTwinRcExclusionP228:
    """W3: the dead RC terms are gone; the ordering invariant is
    explicit; the behavioral parity holds."""

    def test_no_dead_rc_term_in_the_apportionment_block(self) -> None:
        """THE W3 ROW: the apportionment block carries no
        ``(v_box1 - v_rc_value)`` dead term — the RC-excluded basis
        is stated directly (v_box1 is pre-RC there; the dead
        subtraction was always 0)."""
        body = _twin_body()
        assert "v_box1 - v_rc_value" not in body, (
            "the apportionment block still carries the dead "
            "- v_rc_value term (the variable is always 0 at that "
            "point — its only assignment is the later SELECT INTO); "
            "remove the dead terms, keep the pre-RC reading explicit"
        )

    def test_the_rc_value_is_still_assigned_before_box1_joins_it(
        self,
    ) -> None:
        """The ordering invariant (the control): the RC SELECT INTO
        precedes the Box-1 join — the twin's RC figures land before
        they feed Boxes 1/6/14."""
        body = _twin_body()
        select_into = body.find("INTO v_rc_value")
        box1_join = body.find("v_box1 := v_box1 + v_rc_value")
        assert select_into != -1 and box1_join != -1, (
            "the twin must carry the RC SELECT INTO and the Box-1 join"
        )
        assert select_into < box1_join, (
            "the RC SELECT INTO must precede the Box-1 join (the "
            "ordering invariant the lesson comment pins)"
        )

    def test_the_twin_insert_carries_the_stored_oos_column(self) -> None:
        """The W1 twin half (source pin): the INSERT column list
        carries box13_out_of_scope beside the P183 pair."""
        body = _twin_body()
        assert re.search(
            r"box13_document_basis,\s*\n\s*box13_gl_variance,\s*\n\s*"
            r"box13_out_of_scope,",
            body,
        ), (
            "the twin's INSERT column list must carry "
            "box13_out_of_scope (beside the P183 pair — the stored "
            "OOS truth the serializer reads)"
        )
        assert "v_box13_out_of_scope" in body, (
            "the OOS variable must still be computed (the SELECT INTO the P227 fix ordered)"
        )

    def test_the_rc_apportionment_parity_holds_behaviorally(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: object,
        test_user: AppUser,
    ) -> None:
        """The behavioral regression guard (the p148 shape, held
        through the dead-term removal): an RC business's apportionment
        basis excludes the RC value — (Box1 200 − RC 100) / 200 = 50%.
        """
        org = test_organisation
        contact = create_test_contact(org)
        _hex = uuid4().hex[:8]
        std_code = TaxCode.objects.create(
            org=org,
            code=f"TX{_hex}",
            name="TX",
            description="std",
            rate=Decimal("0.0900"),
            is_gst_charged=True,
            is_input=False,
            is_output=True,
            is_claimable=True,
            is_active=True,
            effective_from=date(2024, 1, 1),
            f5_supply_box=1,
            f5_tax_box=6,
        )
        es_code = TaxCode.objects.create(
            org=org,
            code=f"ES{_hex}",
            name="ES",
            description="exempt",
            rate=Decimal("0.0000"),
            is_gst_charged=False,
            is_input=False,
            is_output=True,
            is_claimable=True,
            is_active=True,
            effective_from=date(2024, 1, 1),
            f5_supply_box=3,
        )
        rc_code = TaxCode.objects.create(
            org=org,
            code=f"RS{_hex}",
            name="RS",
            description="rc",
            rate=Decimal("0.0900"),
            is_gst_charged=True,
            is_input=True,
            is_output=False,
            is_claimable=True,
            is_reverse_charge=True,
            is_active=True,
            effective_from=date(2024, 1, 1),
            f5_purchase_box=5,
            f5_tax_box=7,
        )
        _sale(
            org,
            contact,
            std_code,
            test_accounts["4000"],
            Decimal("100.00"),
            Decimal("9.00"),
            user_id=test_user.id,
        )
        _sale(
            org,
            contact,
            es_code,
            test_accounts["4000"],
            Decimal("100.00"),
            Decimal("0.00"),
            user_id=test_user.id,
        )
        _purchase(
            org,
            contact,
            rc_code,
            test_accounts["5000"],
            Decimal("100.00"),
            Decimal("9.00"),
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(org.id), "2024-01-01", "2024-01-31"],
            )
            row = GSTReturn.objects.get(id=cursor.fetchone()[0])
        assert row.box1_std_rated_supplies == Decimal("200.0000"), (
            "Box 1 includes the RC deemed-supply (the P95 rule — the "
            "discriminator that makes the basis exclusion observable)"
        )
        assert row.apportionment_rate == 50, (
            "the RC value leaves the apportionment formula — the "
            "dead-term removal is numerically identity-preserving "
            "(the P145 basis: (200 − 100) / 200)"
        )
