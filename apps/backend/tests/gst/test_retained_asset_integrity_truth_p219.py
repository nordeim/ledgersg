"""
P219 (the 2026-12-15 reports' LSG-L04 class, the LAST actionable
code-level residual) — the retained-asset integrity-truth wave.

The audits' finding class (carried by report 4's LSG-L04 + report 1's
LSG7-L02 twin, validated at source THIS session at
``gst/services/return_service.py:2658``): the F8 retained-asset
declaration's ``except IntegrityError`` unconditionally returns the
duplicate-description refusal (``retained_asset_duplicate``) — every
UNRELATED violation (a CHECK, an FK, a different unique constraint)
wears the misleading "already on the schedule … rename the entry"
remedy and loses its actual category. The organisation seam's own
``_integrity_error_is_uen_unique`` (P217) and the period-create's
P206 narrowing are the precedent; this sibling never narrowed.

The fix: the catch consults the sqlstate + the constraint NAME
(``uq_retained_asset_description`` — the DDL's own
UNIQUE(return_id, description)). The named violation keeps the typed
duplicate refusal (the standing contract, unchanged); every other
violation re-raises through the honest typed refusal
(``retained_asset_refused`` carrying the violation's own text) —
never the raw 500, never the misleading remedy.

The gate rows:

1. the duplicate-description contract (the controls — green before
   and after);
2. the truth rows — a non-unique violation surfaces the honest
   refusal (RED on the P218 tree: today everything maps to the
   duplicate remedy);
3. the source-level pin — the catch consults the sqlstate + the
   constraint name;
4. the narrowing invariant — a 23505 from a DIFFERENT unique
   constraint also refuses honestly (the sqlstate alone is never
   sufficient).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

_THE_CONSTRAINT = "uq_retained_asset_description"


# ---------------------------------------------------------------------------
# the fixtures (the p189/p195 house shapes)
# ---------------------------------------------------------------------------


@pytest.fixture
def filed_period(test_organisation: Organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (the p111 fixture shape — the
    F8's segment source)."""
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=Decimal("900.0000"),
        box8_net_gst=Decimal("900.0000"),
        box18_net_gst_copy=Decimal("900.0000"),
        box20_total_tax=Decimal("900.0000"),
    )


@pytest.fixture
def draft_f8(test_organisation: Organisation, filed_period: GSTReturn) -> GSTReturn:
    """A DRAFT F8 on the filed period (the P111 shape: dereg
    2026-04-30, the segment Feb 1 → Apr 30)."""
    test_organisation.gst_dereg_date = date(2026, 4, 30)
    test_organisation.save(update_fields=["gst_dereg_date"])
    return GSTReturnService.create_f8_final(org_id=test_organisation.id)


def _add(draft_f8: GSTReturn, description: str) -> object:
    """The declaration seam call (the p189 house shape)."""
    return GSTReturnService.add_retained_asset(
        org_id=draft_f8.org_id,
        return_id=draft_f8.id,
        description=description,
        open_market_value=Decimal("4500.00"),
        input_tax_claimed=True,
    )


def _foreign_violation(sqlstate: str, constraint: str) -> Exception:
    """A synthetic IntegrityError wearing the given sqlstate +
    constraint name (the psycopg diagnostic shape the service
    consults — the P206/P217 precedent's own probe)."""
    from django.db import IntegrityError

    err = IntegrityError(
        f'duplicate key value violates unique constraint "{constraint}"'
        if sqlstate == "23505"
        else f'new row violates check constraint "{constraint}"'
    )
    # the sqlstate + constraint ride the __cause__'s psycopg shape (the
    # pgcode + the diag.constraint_name the service's cause-walk reads)
    class _Pgcause(BaseException):
        pgcode = sqlstate
        diag = type("diag", (), {"constraint_name": constraint})()

        def __init__(self) -> None:
            super().__init__(f'violation {constraint} [{sqlstate}]')

    err.__cause__ = _Pgcause()
    return err


# ---------------------------------------------------------------------------
# 1. the duplicate-description contract (the controls)
# ---------------------------------------------------------------------------


class TestTheDuplicateContractP219:
    def test_the_named_violation_keeps_the_typed_refusal(
        self, draft_f8: GSTReturn
    ) -> None:
        """The standing contract, pinned: the DDL's own
        UNIQUE(return_id, description) violation answers the typed
        ``retained_asset_duplicate`` refusal whose message carries the
        description (green before and after — the control row)."""
        _add(draft_f8, "Machinery lathe")
        with pytest.raises(ValidationError) as exc:
            _add(draft_f8, "Machinery lathe")
        assert exc.value.code == "retained_asset_duplicate"
        assert "already on the schedule" in str(exc.value)
        assert "Machinery lathe" in str(exc.value)


# ---------------------------------------------------------------------------
# 2. the truth rows (RED on the P218 tree)
# ---------------------------------------------------------------------------


class TestTheIntegrityTruthP219:
    def test_a_foreign_check_violation_is_honest(
        self,
        draft_f8: GSTReturn,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """The truth row: a NON-unique violation (a CHECK-class
        refusal) surfaces the honest ``retained_asset_refused``
        carrying the violation's own text — never the misleading
        duplicate remedy (RED on the P218 tree: today everything maps
        to the duplicate refusal)."""
        def _raising_create(**kwargs: Any) -> None:
            raise _foreign_violation("23514", "chk_retained_asset_inputs")

        monkeypatch.setattr(
            "apps.gst.services.return_service.RetainedAsset.objects.create",
            _raising_create,
        )
        with pytest.raises(ValidationError) as exc:
            _add(draft_f8, "Delivery van")
        assert exc.value.code == "retained_asset_refused", (
            "a CHECK violation must refuse honestly, not wear the "
            "duplicate-description remedy"
        )
        assert "chk_retained_asset_inputs" in str(exc.value)

    def test_a_foreign_unique_violation_is_honest(
        self,
        draft_f8: GSTReturn,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """The narrowing invariant: a 23505 from a DIFFERENT unique
        constraint also refuses honestly — the sqlstate ALONE is never
        sufficient (the belt-and-braces row; the L04 lesson from the
        organisation seam applied verbatim)."""
        def _raising_create(**kwargs: Any) -> None:
            raise _foreign_violation("23505", "uq_retained_asset_some_future_key")

        monkeypatch.setattr(
            "apps.gst.services.return_service.RetainedAsset.objects.create",
            _raising_create,
        )
        with pytest.raises(ValidationError) as exc:
            _add(draft_f8, "Forklift")
        assert exc.value.code == "retained_asset_refused", (
            "a foreign unique constraint must refuse honestly — the "
            "sqlstate alone never maps to the duplicate remedy"
        )


# ---------------------------------------------------------------------------
# 3. the source-level pin
# ---------------------------------------------------------------------------


class TestTheSourceLevelPinP219:
    def test_the_catch_consults_the_sqlstate_and_constraint(self) -> None:
        """The house convention for one-row seams (the P218 gate's own
        inspect-style pin): the catch site consults the sqlstate AND
        the constraint name — the narrowing is the code, not the
        luck."""
        import inspect

        source = inspect.getsource(
            __import__(
                "apps.gst.services.return_service", fromlist=["x"]
            )
        )
        assert "uq_retained_asset_description" in source, (
            "the catch must pin the DDL's own constraint name "
            "(UNIQUE(return_id, description))"
        )
        assert "retained_asset_refused" in source, (
            "the honest typed refusal must exist at the seam"
        )


# ---------------------------------------------------------------------------
# 4. the narrowing helper's own contract
# ---------------------------------------------------------------------------


class TestTheHelperContractP219:
    def test_the_filter_is_sqlstate_and_constraint(self) -> None:
        """The helper's truth table: (23505, the named constraint)
        maps to the duplicate refusal; every other pair refuses
        honestly."""
        from apps.gst.services.return_service import (
            _integrity_error_is_retained_asset_duplicate,
        )

        assert _integrity_error_is_retained_asset_duplicate(
            _foreign_violation("23505", _THE_CONSTRAINT)
        )
        assert not _integrity_error_is_retained_asset_duplicate(
            _foreign_violation("23514", _THE_CONSTRAINT)
        )
        assert not _integrity_error_is_retained_asset_duplicate(
            _foreign_violation("23505", "uq_retained_asset_other_key")
        )
        assert not _integrity_error_is_retained_asset_duplicate(
            _foreign_violation("23503", "fk_retained_asset_return")
        )
