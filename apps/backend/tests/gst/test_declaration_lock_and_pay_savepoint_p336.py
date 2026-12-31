"""P336 / B3 — two transaction-shape rows in the GST return service (the
2026-12-31_1 report's GST-06 / GST-07, LOW; re-validated at source).

- ``declare_incidental_exempt`` read the return row, checked the pool
  (Box 3 − reg 33) and saved — with no row lock: two concurrent
  declarations could both read the pre-declaration pool and both land.
  The row is now taken FOR UPDATE inside one atomic block.
- ``pay_return`` suppressed the settlement allocation's unique-key
  ``IntegrityError`` with NO savepoint: on PostgreSQL an integrity
  error aborts the surrounding transaction, so every later statement
  in the request would fail — the "suppressed" path was never
  survivable. The suppressed create now rides its own savepoint.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone as dj_timezone

from apps.gst.services import GSTReturnService

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db

_SOURCE = Path(__file__).resolve().parents[2] / "apps" / "gst" / "services" / "return_service.py"


def _function(name: str) -> ast.FunctionDef:
    tree = ast.parse(_SOURCE.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError(f"{name} not found")


class TestTheDeclarationLocksItsRow:
    def test_the_read_takes_the_row_for_update(self) -> None:
        func = _function("_declare_incidental_exempt_locked")
        src = ast.unparse(func)
        assert "select_for_update()" in src, "the pool check reads a locked row"

    def test_the_locked_body_runs_inside_one_atomic_block(self) -> None:
        func = _function("declare_incidental_exempt")
        src = ast.unparse(func)
        assert "with transaction.atomic():" in src
        assert "_declare_incidental_exempt_locked(" in src

    def test_the_live_query_carries_for_update(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from datetime import date
        from decimal import Decimal

        from apps.core.models import GSTReturn

        row = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="COMPUTED",
            computed_at=dj_timezone.now(),
            box1_std_rated_supplies=Decimal("100.0000"),
            box3_exempt_supplies=Decimal("500.0000"),
            box4_total_supplies=Decimal("600.0000"),
            box6_output_tax=Decimal("9.0000"),
            box8_net_gst=Decimal("9.0000"),
            box18_net_gst_copy=Decimal("9.0000"),
            box20_total_tax=Decimal("9.0000"),
        )
        with CaptureQueriesContext(connection) as captured:
            GSTReturnService.declare_incidental_exempt(
                org_id=test_organisation.id,
                return_id=row.id,
                value=Decimal("50.0000"),
                reason="P336: incidental exempt supplies",
                actor_id=test_user.id,
            )
        assert any("FOR UPDATE" in q["sql"] for q in captured.captured_queries), [
            q["sql"][:80] for q in captured.captured_queries
        ]


class TestThePaySeamSuppressesInsideASavepoint:
    def test_the_suppressed_create_rides_its_own_atomic(self) -> None:
        func = _function("pay_return")
        found = False
        for node in ast.walk(func):
            if not isinstance(node, ast.With):
                continue
            has_suppress = any(
                isinstance(item.context_expr, ast.Call)
                and getattr(item.context_expr.func, "id", "") == "suppress"
                for item in node.items
            )
            has_atomic = any(
                isinstance(item.context_expr, ast.Call)
                and isinstance(item.context_expr.func, ast.Attribute)
                and item.context_expr.func.attr == "atomic"
                for item in node.items
            )
            if has_suppress:
                assert has_atomic, (
                    "the suppressed IntegrityError needs a savepoint in the SAME "
                    "with statement — otherwise the outer transaction is aborted"
                )
                found = True
        assert found, "the pay seam's suppress site was not found"
