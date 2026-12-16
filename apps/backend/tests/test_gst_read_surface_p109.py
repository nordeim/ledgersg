"""P109/D — the F5 read surface's apportionment block + the reg-28 note.

The detail serializer gains the `apportionment` block (the stored
workings the audit demanded: the residual pool, the basis values,
the whole-percent recovery rate, the apportioned claim, the
de-minimis flag) — pure instance arithmetic, zero extra queries
(the query-budget doctrine). The warnings list gains the reg-28
note when the flag is set: the De Minimis rule DISCLOSES (all input
tax may be claimable) but never auto-claims — the longer-period
test and the reg 26/27 exclusions are operator determinations, so
the computed Box 7 keeps the apportioned figure and the box-override
path (with the REVIEWED gate) is the filing remedy.

P109/C — the date-line residue (R2-M-05's last production site):
the standing no-bare-today gate (the P107 no-print precedent). The
P84 date-line doctrine made structural: production code derives its
dates from the timezone-aware clock (timezone.now() /
timezone.localdate()), never bare date.today()/datetime.now() —
between 16:00 UTC and midnight UTC (00:00–08:00 SGT) the two
disagree, and a bare date resolves the wrong effective boundary.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from apps.core.models import GSTReturn
from apps.gst.serializers import GSTReturnDetailSerializer

if TYPE_CHECKING:
    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db


def _return(test_organisation, **kwargs) -> GSTReturn:
    """A COMPUTED return with the caller's figures. The derived boxes
    are recomputed so the DB CHECKs (chk_box4_total, chk_box8_net,
    chk_box18_net, chk_box20_total) hold at status COMPUTED."""
    defaults: dict = {
        "org_id": test_organisation.id,
        "period_start": date(2024, 1, 1),
        "period_end": date(2024, 1, 31),
        "filing_due_date": date(2024, 2, 29),
        "status": "COMPUTED",
        "box1_std_rated_supplies": Decimal("1000.00"),
        "box4_total_supplies": Decimal("1000.00"),
        "box6_output_tax": Decimal("90.00"),
        "box7_input_tax_claimable": Decimal("0"),
        "box8_net_gst": Decimal("90.00"),
        "box13_total_revenue": Decimal("1000.00"),
        # P227: the honest basis a REAL computed return carries (the
        # compute writes basis + variance together — the basis-unset
        # synthetic shape never occurs in production, and the P227
        # derived-OOS disclosure reads the identity GL − basis −
        # variance; the tie shape keeps the warnings quiet)
        "box13_document_basis": Decimal("1000.00"),
        "box18_net_gst_copy": Decimal("90.00"),
        "box20_total_tax": Decimal("90.00"),
        "residual_input_tax": Decimal("0.0000"),
        "apportionment_rate": None,
        "apportioned_input_tax": Decimal("0.0000"),
        "de_minimis_satisfied": False,
    }
    defaults.update(kwargs)
    # the derived identities (the DB CHECKs enforce them at COMPUTED):
    # box4 = 1+2+3, box18 = box8, box20 = 18+19 — recomputed from the
    # caller's values (the P108 helper's own discipline)
    defaults["box4_total_supplies"] = (
        defaults.get("box1_std_rated_supplies", Decimal("0"))
        + defaults.get("box2_zero_rated_supplies", Decimal("0"))
        + defaults.get("box3_exempt_supplies", Decimal("0"))
    )
    defaults["box18_net_gst_copy"] = defaults["box8_net_gst"]
    defaults["box20_total_tax"] = defaults["box18_net_gst_copy"] + defaults.get(
        "box19_deferred_import_gst", Decimal("0")
    )
    return GSTReturn.objects.create(**defaults)


class TestApportionmentBlock:
    def test_the_block_exposes_the_stored_workings(self, test_organisation) -> None:
        row = _return(
            test_organisation,
            box2_zero_rated_supplies=Decimal("0.00"),
            box3_exempt_supplies=Decimal("650.00"),
            residual_input_tax=Decimal("9.0000"),
            apportionment_rate=61,
            apportioned_input_tax=Decimal("5.49"),
        )
        data = GSTReturnDetailSerializer(row).data
        apportionment = data["apportionment"]
        assert apportionment["residual_input_tax"] == "9.00"
        assert apportionment["taxable_supplies"] == "1000.00"
        assert apportionment["total_supplies"] == "1650.00"
        assert apportionment["recovery_rate"] == 61
        assert apportionment["apportioned_input_tax"] == "5.49"
        assert apportionment["de_minimis_satisfied"] is False

    def test_a_plain_return_carries_the_zeroed_block(self, test_organisation) -> None:
        row = _return(test_organisation)
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["residual_input_tax"] == "0.00"
        assert data["apportionment"]["recovery_rate"] is None

    def test_the_unattributed_rate_stays_null(self, test_organisation) -> None:
        row = _return(
            test_organisation,
            residual_input_tax=Decimal("9.0000"),
            apportionment_rate=None,
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["recovery_rate"] is None
        assert data["apportionment"]["apportioned_input_tax"] == "0.00"


class TestDeMinimisWarning:
    def test_the_reg28_note_fires_when_the_flag_is_set(self, test_organisation) -> None:
        row = _return(
            test_organisation,
            box3_exempt_supplies=Decimal("1000.00"),
            box1_std_rated_supplies=Decimal("100000.00"),
            de_minimis_satisfied=True,
        )
        data = GSTReturnDetailSerializer(row).data
        warnings = " ".join(data["warnings"]).lower()
        assert "de minimis" in warnings
        assert "box 7" in warnings or "box7" in warnings

    def test_the_flag_off_keeps_the_warnings_quiet(self, test_organisation) -> None:
        row = _return(
            test_organisation,
            box3_exempt_supplies=Decimal("500.00"),
            box4_total_supplies=Decimal("1500.00"),
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["warnings"] == []

    def test_the_mixing_warning_names_the_modelled_apportionment(
        self, test_organisation: Organisation
    ) -> None:
        """P109 rewrites the P108 mixing note for the new reality: the
        residual codes ARE apportioned now (the standard method); the
        directly-exempt attribution leg stays unmodelled."""
        row = _return(
            test_organisation,
            box3_exempt_supplies=Decimal("500.00"),
            box14_reverse_charge_supplies=Decimal("1000.00"),
        )
        data = GSTReturnDetailSerializer(row).data
        warnings = " ".join(data["warnings"]).lower()
        assert "apportionment" in warnings
        assert "residual" in warnings
        assert "does not model" not in warnings, (
            "the old blanket clause is gone — the residual leg IS modelled"
        )


# ---------------------------------------------------------------------------
# P109/C — the no-bare-today standing gate (the P107 no-print precedent)
# ---------------------------------------------------------------------------


class TestNoBareTodayInProductionCode:
    def test_no_bare_clock_calls_in_apps_common_config(self) -> None:
        """R2-M-05's residue closed structurally: production code never
        calls a bare ``.today()`` / ``datetime.now()`` / ``datetime.utcnow()``
        (any receiver — the closed site read ``date_type.today()``) —
        the timezone-aware clock only (timezone.now() / localdate()).
        Comment lines and noqa-marked lines are exempt; the P84
        date-line doctrine (a bare date resolves the wrong effective
        boundary inside the 00:00–08:00 SGT window) is now structural."""
        backend_root = Path(__file__).resolve().parents[1]
        offenders = []
        for area in ("apps", "common", "config"):
            for path in (backend_root / area).rglob("*.py"):
                if "test" in path.parts or "tests" in path.parts:
                    continue
                for lineno, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), start=1
                ):
                    stripped = line.strip()
                    if stripped.startswith("#") or "noqa" in line:
                        continue
                    bare = (
                        ".today()" in stripped
                        or "datetime.now(" in stripped
                        or "datetime.utcnow(" in stripped
                    )
                    if bare:
                        offenders.append(f"{path.relative_to(backend_root)}:{lineno}")
        assert offenders == [], f"bare clock calls remain: {offenders}"
