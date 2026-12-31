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

P337 (the P336 review's L3) narrows the second row: the savepoint made
the ``suppress(IntegrityError)`` EFFECTIVE for the first time — and it
swallowed EVERY integrity error, not only the duplicate key. The ledger
row's table also carries ``CHECK (amount > 0)``; a non-duplicate
integrity failure at the create would have committed the one-shot
payment stamps with NO ledger row (the exact divergence the seam's own
comment says must never happen). Only SQLSTATE 23505 is the idempotent
skip now; anything else propagates and the payment stamp rolls back.

P338 (the P337 audit's L1) reshapes the same seam to the canonical
``get_or_create`` form: the ``except IntegrityError`` sits OUTSIDE the
savepoint atomic (``try: with transaction.atomic(): create(...)`` /
``except IntegrityError``), so the clean exit rides the atomic's own
documented exception path instead of ``Model.save()``'s internal
``mark_for_rollback_on_error`` flag — a duplicate raised through RAW
SQL (the audit's refactor direction, which never touches that internal
mark) is swallowed with the outer transaction left USABLE, and a
subsequent ORM write in the same outer atomic commits.
"""

from __future__ import annotations

import ast
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from django.db import IntegrityError, connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone as dj_timezone

from apps.gst.services import GSTReturnService

if TYPE_CHECKING:
    from apps.core.models import AppUser, GSTReturn, Organisation

pytestmark = pytest.mark.django_db

_SOURCE = Path(__file__).resolve().parents[2] / "apps" / "gst" / "services" / "return_service.py"


def _function(name: str) -> ast.FunctionDef:
    tree = ast.parse(_SOURCE.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError(f"{name} not found")


def _caught_names(handler: ast.ExceptHandler) -> set[str]:
    """The exception NAMES an ``except`` clause names (``except A`` or
    ``except (A, B)`` — the bare/attribute shapes answer empty)."""
    caught = handler.type
    if isinstance(caught, ast.Name):
        return {caught.id}
    if isinstance(caught, ast.Tuple):
        return {elt.id for elt in caught.elts if isinstance(elt, ast.Name)}
    return set()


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
        """The savepoint pin (P336/B3) — the integrity handling reads the
        create's failure through its OWN ``transaction.atomic()`` block's
        exception exit, so the swallowed duplicate never aborts the outer
        transaction. P338 (the P337 audit's L1) re-aimed the pin at the
        canonical ``get_or_create`` shape: the try holds the savepoint
        atomic (atomic block → the create) and the narrow ``except
        IntegrityError`` sits OUTSIDE it (P337 had it inside — a clean
        exit that leaned on the ORM's internal mark-for-rollback). The
        pin's meaning is unchanged: a savepoint + a narrow except that
        re-raises every non-unique violation."""
        func = _function("pay_return")
        found = False
        for node in ast.walk(func):
            if not isinstance(node, ast.Try):
                continue
            # the try's BODY directly holds the savepoint atomic …
            savepoints = [
                item
                for item in node.body
                if isinstance(item, ast.With)
                and any(
                    isinstance(entry.context_expr, ast.Call)
                    and isinstance(entry.context_expr.func, ast.Attribute)
                    and entry.context_expr.func.attr == "atomic"
                    for entry in item.items
                )
            ]
            if not savepoints:
                continue
            # … the savepoint holds the create …
            creates = [
                call
                for sp in savepoints
                for call in ast.walk(sp)
                if isinstance(call, ast.Call)
                and getattr(call.func, "attr", "") == "create"
            ]
            # … and the narrow IntegrityError handler rides the TRY
            # (outside the savepoint — the atomic's own exception exit
            # does the restore)
            handlers = [
                handler
                for handler in node.handlers
                if "IntegrityError" in _caught_names(handler)
            ]
            if not (creates and handlers):
                continue
            for sp in savepoints:
                assert not any(
                    isinstance(inner, ast.ExceptHandler) for inner in ast.walk(sp)
                ), (
                    "the except sits OUTSIDE the savepoint — the atomic's own "
                    "exception exit restores the transaction"
                )
            assert "suppress(" not in ast.unparse(node), (
                "the blanket suppress(IntegrityError) is gone — only the "
                "duplicate (SQLSTATE 23505) is swallowed"
            )
            assert "_is_unique_violation(" in ast.unparse(node), (
                "the handler re-raises everything that is not the duplicate key"
            )
            found = True
        assert found, "the pay seam's savepoint + IntegrityError site was not found"


class _SimulatedCheckViolationError(Exception):
    """A chained DB error of the check-violation class (SQLSTATE 23514) —
    the shape the handler must NOT swallow."""

    sqlstate = "23514"


def _filed_f5(org: Organisation) -> GSTReturn:
    """A FILED F5 with a positive Box 8 — payable (the p149 fixture shape;
    the box figures satisfy the derived-box CHECKs)."""
    from apps.core.models import GSTReturn

    return GSTReturn.objects.create(
        org=org,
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


def _pay(row: GSTReturn, actor: AppUser) -> GSTReturn:
    return GSTReturnService.pay_return(
        org_id=row.org_id,
        return_id=row.id,
        actor_id=actor.id,
        payment_date=date(2026, 2, 15),
        payment_amount=Decimal("900.0000"),
        payment_reference="GIRO-P337",
    )


class TestThePaySeamSwallowsOnlyTheDuplicate:
    def test_the_driver_exposes_the_sqlstate_on_the_chained_db_error(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The live probe the handler's detection rides: a REAL duplicate
        on the seam key surfaces as ``IntegrityError`` whose ``__cause__``
        carries the SQLSTATE (psycopg 3 names it ``sqlstate``; ``pgcode``
        is read as the version-tolerant twin). The bare Django exception
        carries neither — the handler MUST read the cause."""
        from django.db import transaction

        from apps.core.models import GSTSettlementAllocation

        row = _filed_f5(test_organisation)

        def _allocate() -> None:
            GSTSettlementAllocation.objects.create(
                org=test_organisation,
                gst_return=row,
                idempotency_key=f"pay-seam:{row.id}",
                allocation_type="PAYMENT",
                amount=Decimal("900.0000"),
                payment_date=date(2026, 2, 15),
                payment_reference="GIRO-P337",
                recorded_by=test_user,
            )

        _allocate()
        with pytest.raises(IntegrityError) as excinfo, transaction.atomic():
            _allocate()
        assert getattr(excinfo.value.__cause__, "sqlstate", None) == "23505", (
            "the unique-violation SQLSTATE rides the chained DB error"
        )

    def test_a_real_duplicate_under_the_seam_key_is_still_swallowed(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The idempotent skip survives: a REVERSED allocation already
        holding the seam key (the manual-allocation shape the comment
        names) makes the create a REAL duplicate — the payment records,
        the standing row is left as it was, exactly one ledger row."""
        from apps.core.models import GSTSettlementAllocation

        row = _filed_f5(test_organisation)
        standing = GSTSettlementAllocation.objects.create(
            org=test_organisation,
            gst_return=row,
            idempotency_key=f"pay-seam:{row.id}",
            allocation_type="PAYMENT",
            amount=Decimal("900.0000"),
            payment_date=date(2026, 2, 15),
            payment_reference="MANUAL-P337",
            recorded_by=test_user,
            status="REVERSED",
        )

        paid = _pay(row, test_user)

        paid.refresh_from_db()
        assert paid.paid_at is not None, "the payment stamp lands past the duplicate"
        assert paid.payment_reference == "GIRO-P337"
        allocations = list(GSTSettlementAllocation.objects.filter(gst_return=row))
        assert len(allocations) == 1, "the standing row is left standing — never two"
        assert allocations[0].pk == standing.pk
        assert allocations[0].status == "REVERSED"

    def test_a_non_unique_integrity_error_propagates_and_rolls_the_stamp_back(
        self, test_organisation: Organisation, test_user: AppUser, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """THE P337 row: a check violation (SQLSTATE 23514 — the ledger's
        ``CHECK (amount > 0)`` class) raised at the create is NOT the
        duplicate — it propagates, and the one-shot payment stamp the
        seam wrote a moment earlier rolls back with it (the stamps and
        the ledger row never diverge)."""
        from apps.core.models import GSTSettlementAllocation

        row = _filed_f5(test_organisation)
        simulated = IntegrityError("simulated check violation (P337 test)")
        simulated.__cause__ = _SimulatedCheckViolationError("amount <= 0")

        def _refusing_create(**_kwargs: object) -> None:
            raise simulated

        monkeypatch.setattr(
            GSTSettlementAllocation.objects, "create", _refusing_create
        )

        with pytest.raises(IntegrityError) as excinfo:
            _pay(row, test_user)

        assert excinfo.value is simulated, "the non-duplicate error reaches the caller"
        row.refresh_from_db()
        assert row.paid_at is None, "the payment stamp rolled back with the failed ledger row"
        assert row.payment_reference is None or row.payment_reference == ""
        assert not GSTSettlementAllocation.objects.filter(gst_return=row).exists()

    def test_a_bare_integrity_error_with_no_db_cause_propagates(
        self, test_organisation: Organisation, test_user: AppUser, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Fail-closed on the unknown shape: an IntegrityError that chains
        no DB error (no SQLSTATE to read) is never read as the duplicate."""
        from apps.core.models import GSTSettlementAllocation

        row = _filed_f5(test_organisation)
        bare = IntegrityError("no cause (P337 test)")

        def _refusing_create(**_kwargs: object) -> None:
            raise bare

        monkeypatch.setattr(GSTSettlementAllocation.objects, "create", _refusing_create)

        with pytest.raises(IntegrityError):
            _pay(row, test_user)

        row.refresh_from_db()
        assert row.paid_at is None

    def test_a_driver_level_duplicate_leaves_the_outer_transaction_usable(
        self, test_organisation: Organisation, test_user: AppUser, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """P338 (the audit's L1): the swallow must not ride the ORM's
        internal mark-for-rollback. The seam's create is replayed through
        RAW SQL (the audit's refactor direction — an INSERT on the
        driver that never passes through ``Model.save()``'s internal
        ``mark_for_rollback_on_error``, so nothing sets
        ``needs_rollback``): the duplicate must still be swallowed and
        the outer transaction must stay USABLE — a subsequent ORM write
        in the SAME outer atomic commits. The inside-atomic handler
        shape relied on the ORM's flag for the clean exit and turned
        this exact duplicate into an error (the aborted transaction
        failed the savepoint release); the handler sits OUTSIDE the
        savepoint atomic now, so the atomic's own exception exit does
        the restore — the documented path, no internals required."""
        from django.db import transaction

        from apps.core.models import GSTSettlementAllocation

        row = _filed_f5(test_organisation)
        standing = GSTSettlementAllocation.objects.create(
            org=test_organisation,
            gst_return=row,
            idempotency_key=f"pay-seam:{row.id}",
            allocation_type="PAYMENT",
            amount=Decimal("900.0000"),
            payment_date=date(2026, 2, 15),
            payment_reference="MANUAL-P338",
            recorded_by=test_user,
            status="REVERSED",
        )

        def _raw_sql_create(**kwargs: Any) -> None:
            """The raw-SQL twin of the seam's create — the same INSERT
            the ORM would issue, driven straight through the cursor so
            the raised duplicate never touches the ORM's save internals."""
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO gst.settlement_allocation "
                    "(org_id, return_id, idempotency_key, allocation_type, "
                    "amount, payment_date, payment_reference, recorded_by) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    [
                        kwargs["org_id"],
                        kwargs["gst_return_id"],
                        kwargs["idempotency_key"],
                        kwargs["allocation_type"],
                        kwargs["amount"],
                        kwargs["payment_date"],
                        kwargs["payment_reference"],
                        kwargs["recorded_by_id"],
                    ],
                )
            raise AssertionError("unreachable — the INSERT duplicates the seam key")

        monkeypatch.setattr(GSTSettlementAllocation.objects, "create", _raw_sql_create)

        marker_key = f"p338-marker:{row.id}"
        with transaction.atomic():
            paid = _pay(row, test_user)  # the driver-level duplicate, swallowed
            # the subsequent ORM write in the SAME outer atomic — the
            # transaction-usability probe (bulk_create bypasses the
            # patched ``create``, so this is a genuine ORM INSERT)
            GSTSettlementAllocation.objects.bulk_create(
                [
                    GSTSettlementAllocation(
                        org=test_organisation,
                        gst_return=row,
                        idempotency_key=marker_key,
                        allocation_type="PAYMENT",
                        amount=Decimal("1.0000"),
                        payment_date=date(2026, 2, 15),
                        payment_reference="P338-MARKER",
                        recorded_by=test_user,
                    )
                ]
            )

        paid.refresh_from_db()
        assert paid.paid_at is not None, "the payment records past the driver-level duplicate"
        allocations = list(GSTSettlementAllocation.objects.filter(gst_return=row))
        assert {a.idempotency_key for a in allocations} == {
            f"pay-seam:{row.id}",
            marker_key,
        }, "the standing row is left standing and the marker write committed"
        assert allocations[0].pk == standing.pk or allocations[1].pk == standing.pk
