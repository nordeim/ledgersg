"""P135 — the fallback hard warning on every API consumer (audit 2's
H-03, the envelope legs).

The 2026-12-08 independent audit (report 2, H-03 — the F5 FX fallback
residual) names the remaining legs: "propagate the count into every
export/consumer, **recompute-time hard warning for FX rows**, RED-first
FX filing test from COMPUTED, filer-runbook note." The from-COMPUTED
filing test closed in P125; the count already rides the row (P120 —
``gst.return.legacy_fallback_rows``), the compute log (P120), the web
F5-panel note (P124), the REVIEWED filing gate (P125), and the DB
trigger trail. What the audit's "every export/consumer" census still
lacks: the **API envelope's warning semantics** — the detail
serializer surfaces the count as a bare int inside the apportionment
block; an API consumer (the CLI operator, the integration partner)
gets no actionable warning; the "recompute-time hard warning" is a
logger-only line, invisible to any non-log consumer.

The P135 contract (the one-seam fix — the serializer's existing P108/E
statutory ``warnings`` list):

- ``GSTReturnDetailSerializer.get_warnings`` appends the fallback entry
  when ``legacy_fallback_rows > 0`` — and the list rides EVERY consumer
  of the serializer: the detail GET, the generate/recompute POST
  (the audit's named "recompute-time hard warning"), the file POST, the
  review and pay envelopes;
- the message carries the count + the consequence + the two remedies
  (re-stamp and recompute, or the REVIEWED transition before filing);
- the stamped period (count 0) stays quiet — the normal case never
  grows a warning entry (the P124 quiet-at-zero design pin);
- the FILED record's disclosure persists — the warning never disappears
  from a filed fallback-riding return.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import GSTReturn, InvoiceLine
from apps.gst.services import GSTReturnService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, Organisation, TaxCode

pytestmark = pytest.mark.django_db


def _hex() -> str:
    import uuid

    return uuid.uuid4().hex[:6]


def _legacy_unstamped_sale(org, contact, tax_code, account, net, gst):
    """A pre-P82 shape: base columns missing (0) — the COALESCE
    fallback reads the transaction-currency columns (the P120 helper)."""
    doc = create_test_invoice(
        org, contact, document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 20), due_date=date(2024, 2, 20),
        status="APPROVED", total_excl=net, gst_total=gst, total_incl=net + gst,
        document_number=f"INV-P135L-{_hex()}", currency="USD",
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="legacy unstamped",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate,
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=Decimal("0"), base_gst_amount=Decimal("0"),
    )
    return doc


def _stamped_sale(org, contact, tax_code, account, net, gst):
    doc = create_test_invoice(
        org, contact, document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 15), due_date=date(2024, 2, 15),
        status="APPROVED", total_excl=net, gst_total=gst, total_incl=net + gst,
        document_number=f"INV-P135S-{_hex()}", currency="SGD",
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="stamped",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate,
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=net, base_gst_amount=gst,
    )
    return doc


def _draft_return(org):
    return GSTReturn.objects.create(
        org=org, return_type="F5",
        period_start=date(2024, 1, 1), period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29), status="DRAFT",
    )


def _warnings_payload(return_instance) -> list:
    """The serializer's warnings list — the surface EVERY gst envelope
    rides (detail GET / generate POST / file POST / review / pay)."""
    from apps.gst.serializers import GSTReturnDetailSerializer

    return list(GSTReturnDetailSerializer(return_instance).data["warnings"])


class TestTheFallbackWarningEnvelope:
    def test_the_generate_envelope_carries_the_fallback_warning(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The audit's named leg — the recompute-time hard warning:
        the generate/recompute envelope carries the fallback entry
        (not just the logger line and the bare int)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _legacy_unstamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("500.00"), Decimal("45.00"),
        )
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.legacy_fallback_rows == 1
        warnings = _warnings_payload(computed)
        assert any("legacy fallback row" in w.lower() for w in warnings), (
            "H-03's recompute-time hard warning: the generate envelope "
            "must carry the fallback entry in its warnings list — the "
            "API consumer's actionable signal (the log line is not an "
            "API surface)"
        )

    def test_the_message_pins_the_count_and_the_remedies(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The warning is actionable: the count is named, the
        consequence (the SGD statutory boxes may be misstated) is
        named, and BOTH remedies (re-stamp + recompute; the REVIEWED
        transition) are named."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _legacy_unstamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("500.00"), Decimal("45.00"),
        )
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        entry = next(
            w for w in _warnings_payload(computed)
            if "legacy fallback row" in w.lower()
        )
        lowered = entry.lower()
        assert "1" in entry, "the count is named"
        assert "misstat" in lowered, "the consequence is named"
        assert "re-stamp" in lowered, "remedy 1 (re-stamp + recompute) is named"
        assert "reviewed" in lowered, "remedy 2 (the REVIEWED transition) is named"

    def test_the_stamped_period_stays_quiet(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The P124 quiet-at-zero design pin on the API surface: a
        fully-stamped period's warnings list carries NO fallback entry."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.legacy_fallback_rows == 0
        assert not any(
            "legacy fallback row" in w.lower()
            for w in _warnings_payload(computed)
        ), "a stamped period never grows a fallback warning entry"

    def test_the_detail_surface_carries_it(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The every-consumer pin: the detail GET surface (the same
        serializer) carries the entry on a stored fallback return —
        the disclosure is not generate-only."""
        stored = GSTReturn.objects.create(
            org_id=test_organisation.id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            filing_due_date=date(2024, 2, 29),
            status="COMPUTED",
            legacy_fallback_rows=3,
        )
        warnings = _warnings_payload(stored)
        assert any("legacy fallback row" in w.lower() for w in warnings), (
            "the detail surface rides the same serializer — the stored "
            "count must produce the warning there too"
        )
        assert any("3" in w for w in warnings), "the stored count is named"

    def test_the_file_envelope_carries_it(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The FILED record's disclosure persists: after the REVIEWED
        transition and a plain filing, the file envelope (and every
        later read) still carries the fallback entry — the disclosure
        never disappears from the filed statutory record."""
        stored = GSTReturn.objects.create(
            org_id=test_organisation.id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            filing_due_date=date(2024, 2, 29),
            status="COMPUTED",
            legacy_fallback_rows=3,
        )
        reviewed = GSTReturnService.review_return(
            org_id=test_organisation.id,
            return_id=stored.id,
            reviewed_by_id=test_user.id,
        )
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=reviewed.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P135-WARN-1",
        )
        assert filed.status == "FILED"
        warnings = _warnings_payload(filed)
        assert any("legacy fallback row" in w.lower() for w in warnings), (
            "the filed fallback-riding return carries its disclosure on "
            "every read — the audit trail's API half"
        )
