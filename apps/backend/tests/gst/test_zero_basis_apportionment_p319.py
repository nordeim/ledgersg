"""P319/Wave C — the zero-basis apportionment disclosure family (the
2026-12-27 audit report 3's M-02, validated at source this session).

r3's live exhibit: a period whose ONLY transaction was the RS imported
service — output tax 36.00, Box 7 = 0, residual_input_tax 36.00,
recovery_rate null, warnings EMPTY. The residual input tax was
silently dropped with no operator prompt (r3: "do not treat 'no
basis' as 0% recovery without saying so").

The disclosure lane this wave lands (docs/REMEDIATION_PLAN_
2026-12-28_P319.md §1 C): the serializer's warnings list (and the
compute-time log) gain the no-basis warning when the period carries
residual input tax but NO supplies (compute_apportionment's
fail-closed total<=0 lane — rate None): the operator must decide (the
longer-period rate via the box override with workings is the named
remedy — the same lane the De Minimis/reg-33 warnings already name).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.serializers import GSTReturnDetailSerializer

pytestmark = pytest.mark.django_db


def _base_return(
    org: Organisation,
    *,
    residual: Decimal,
    rate: int | None,
    status: str = "COMPUTED",
) -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2026, 4, 1),
        period_end=date(2026, 6, 30),
        filing_due_date=date(2026, 7, 30) + timedelta(days=0),
        status=status,
        computed_at=None,
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("400.00"),
        box6_output_tax=Decimal("36.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("36.00"),
        box13_total_revenue=Decimal("0"),
        box14_reverse_charge_supplies=Decimal("400.00"),
        box18_net_gst_copy=Decimal("36.00"),
        box20_total_tax=Decimal("36.00"),
        residual_input_tax=residual,
        apportionment_rate=rate,
        apportioned_input_tax=Decimal("0"),
    )


class TestZeroBasisApportionmentP319:
    def test_c1_the_rc_only_period_carries_the_no_basis_warning(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """THE r3 M-02 exhibit: residual input tax exists, no supplies
        exist (rate None) — the warnings list names the silent drop: the
        residual was NOT apportioned, and the operator must decide."""
        ret = _base_return(test_organisation, residual=Decimal("36.00"), rate=None)
        data = GSTReturnDetailSerializer(ret).data
        warnings = data.get("warnings") or []
        assert any("no attribution basis" in w.lower() for w in warnings), (
            f"the zero-basis warning is missing: {warnings} — the residual "
            "input tax was silently dropped (r3's M-02 exhibit)"
        )
        the_warning = next(w for w in warnings if "no attribution basis" in w.lower())
        assert "residual" in the_warning.lower()
        assert "operator" in the_warning.lower() or "decision" in the_warning.lower(), (
            "the warning names the operator's own decision (the remedy lane)"
        )

    def test_c2_the_mixed_period_carries_no_such_warning(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: a period WITH supplies (a real rate) carries no
        no-basis warning — the ordinary apportionment lane is not
        noisy."""
        ret = _base_return(
            test_organisation,
            residual=Decimal("36.00"),
            rate=83,
        )
        ret.box1_std_rated_supplies = Decimal("500.00")
        ret.box4_total_supplies = Decimal("500.00")
        ret.box13_total_revenue = Decimal("500.00")
        ret.save()
        data = GSTReturnDetailSerializer(ret).data
        warnings = data.get("warnings") or []
        assert not any("no attribution basis" in w.lower() for w in warnings), (
            f"the mixed period must not carry the no-basis warning: {warnings}"
        )

    def test_c3_the_zero_residual_period_carries_no_warning(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A no-supplies period with NO residual input tax is quiet —
        nothing was dropped, nothing needs deciding."""
        ret = _base_return(test_organisation, residual=Decimal("0.00"), rate=None)
        data = GSTReturnDetailSerializer(ret).data
        warnings = data.get("warnings") or []
        assert not any("no attribution basis" in w.lower() for w in warnings)
