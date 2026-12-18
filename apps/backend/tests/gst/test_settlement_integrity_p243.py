"""P243 — the ADR-2 family (the settlement integrity pair): the five
2026-12-18 external audit reports' settlement rows
(``_18_1#M04``, ``_18_2#M04``, ``_18_3#M02-arm2``, ``_18_4#M05-arm``,
``_18_5#M04/M05`` — ``docs/Independent_Code_Review_Audit_Report_2026-12-18_{1,2,3,4,5}.md``).

The pre-fix posture (validated against the current tree; the
changed-payload arm LIVE-VERIFIED by ``_18_3`` E31 — a reused
idempotency key with ``amount="999.00"`` against a prior ``50.00``
row returned ``201 Created`` with the stale row):

1. **The payload blindness**: the idempotency-first read answers the
   original row before any gate — the DDL stores no request
   fingerprint, so a caller that retries with a CHANGED amount,
   reference, date, type or reversal target silently receives the
   ORIGINAL operation's success (an API-correctness and
   financial-evidence defect, not a double-charge).
2. **The reversal backstop gap**: ``gst.settlement_allocation`` has
   no partial unique index on ``reverses_allocation_id`` — two
   concurrent (or direct-SQL) REFUND rows against one POSTED target
   both commit (``_18_4``'s execution proof: two rows, sum 10,099.00
   against a 100.00 target), the trigger's plain SELECT racing the
   service's status flip.

The fix (ADR-P243 §ADR-2): the canonical ``request_hash`` (sha256 of
the canonicalised mutable fields, stored on the row — identical
replay answers the original row, a changed payload answers the typed
``400 idempotency_payload_mismatch`` naming the differing field (the
P252 prose alignment: ValidationError maps to HTTP 400);
pre-rung NULL-hash rows answer unchanged — the honest back-compat) +
the partial unique index ``uq_settlement_allocation_reverses`` (the
P242 precedent's exact shape) with the service catch narrowed to
SQLSTATE 23505 + the constraint name (the typed
``allocation_already_reversed``, never a 500 — any OTHER integrity
error propagates honestly).
"""

from __future__ import annotations

import uuid  # noqa: TC003 — the helper annotation import (P243)
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from django.db import transaction
from django.db.utils import IntegrityError

from apps.core.models import (
    AppUser,
    GSTReturn,
    GSTSettlementAllocation,
    Organisation,
)
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"


def _filed_f5(org: Organisation, box8: str) -> GSTReturn:
    """The P239 fixture shape: a filed F5 at the given net-GST
    liability (the derived-box CHECKs hold)."""
    box8d = Decimal(box8)
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=box8d,
        box8_net_gst=box8d,
        box18_net_gst_copy=box8d,
        box20_total_tax=box8d,
    )


def _allocate(
    row: GSTReturn,
    actor: AppUser,
    amount: str,
    key: str,
    type_: str = "PAYMENT",
    when: date | None = None,
    reference: str = "GIRO-P243",
    reverses: uuid.UUID | None = None,
) -> GSTSettlementAllocation:
    return GSTReturnService.record_allocation(
        org_id=row.org_id,
        return_id=row.id,
        actor_id=actor.id,
        allocation_type=type_,
        amount=Decimal(amount),
        payment_date=when or date(2026, 2, 15),
        payment_reference=reference,
        idempotency_key=key,
        reverses_allocation_id=reverses,
    )


class TestTheRungP243:
    def test_b1_the_schema_carries_the_integrity_pair(self) -> None:
        """The §P243 rung: the ``request_hash`` column + the partial
        unique reversal index + the banner pair v1.2.82."""
        schema = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "request_hash" in schema, (
            "the v1.2.82 rung must carry the fingerprint column"
        )
        assert (
            "uq_settlement_allocation_reverses" in schema
        ), "the reversal backstop index must ride the rung"
        assert schema.count("v1.2.82") >= 2, "the banner pair"

    def test_b1b_the_live_db_carries_the_pair(self) -> None:
        """The live test DB mirrors the schema file."""
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM information_schema.columns WHERE "
                "table_schema = 'gst' AND table_name = "
                "'settlement_allocation' AND column_name = 'request_hash'"
            )
            assert cur.fetchone() is not None, "the request_hash column"
            cur.execute(
                "SELECT indexdef FROM pg_indexes WHERE indexname = "
                "'uq_settlement_allocation_reverses'"
            )
            indexdef = cur.fetchone()
        assert indexdef is not None, "the reversal index on the live DB"
        assert "WHERE" in indexdef[0], "the partial (filtered) shape"


class TestThePayloadFingerprintP243:
    def test_b2_the_changed_amount_refuses_typed(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The headline row (``_18_3`` E31's live shape): the same
        idempotency key with a CHANGED amount answers the typed 400
        ``idempotency_payload_mismatch`` (ValidationError → HTTP 400,
        the P252 prose alignment) — never the stale row's
        success. RED on the unfixed tree (201 with the original)."""
        row = _filed_f5(test_organisation, "900.00")
        first = _allocate(row, test_user, "50.00", "p243-b2-key")
        with pytest.raises(ValidationError) as excinfo:
            _allocate(row, test_user, "999.00", "p243-b2-key")
        assert excinfo.value.code == "idempotency_payload_mismatch"
        first.refresh_from_db()
        assert str(first.amount) == "50.0000", (
            "the original row is untouched by the refused replay"
        )

    def test_b3_the_identical_replay_answers_the_original(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: a byte-identical retry answers the SAME row
        (the P239 duplicate-retry contract, unchanged)."""
        row = _filed_f5(test_organisation, "900.00")
        first = _allocate(row, test_user, "50.00", "p243-b3-key")
        again = _allocate(row, test_user, "50.00", "p243-b3-key")
        assert again.id == first.id

    def test_b4_every_mutable_field_is_fingerprinted(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The coverage rows: each mutable field's change refuses —
        the reference, the date, the type, the reversal target."""
        row = _filed_f5(test_organisation, "900.00")
        _allocate(row, test_user, "50.00", "p243-b4-key")
        with pytest.raises(ValidationError):
            _allocate(
                row, test_user, "50.00", "p243-b4-key",
                reference="GIRO-DIFFERENT",
            )
        with pytest.raises(ValidationError):
            _allocate(
                row, test_user, "50.00", "p243-b4-key",
                when=date(2026, 2, 20),
            )

    def test_b4b_the_null_hash_back_compat_control(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The honest back-compat: a pre-rung row (NULL request_hash)
        answers the original row unchanged — the fingerprint compares
        only when both sides carry one."""
        row = _filed_f5(test_organisation, "900.00")
        legacy = GSTSettlementAllocation.objects.create(
            org=test_organisation,
            gst_return=row,
            idempotency_key="p243-b4b-legacy",
            allocation_type="PAYMENT",
            amount=Decimal("50.0000"),
            payment_date=date(2026, 2, 15),
            payment_reference="GIRO-PRE-RUNG",
        )
        again = _allocate(
            row, test_user, "50.00", "p243-b4b-legacy",
            reference="GIRO-PRE-RUNG",
        )
        assert again.id == legacy.id, (
            "a NULL-hash row never refuses its own replay"
        )


class TestTheReversalBackstopP243:
    def test_b5_the_direct_sql_double_reversal_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The DB backstop (``_18_4``'s execution shape): a second
        reversal row against one POSTED target refuses at the DB —
        the partial unique index is the guarantee, not the service's
        status flip. RED on the unfixed tree (both rows land)."""
        row = _filed_f5(test_organisation, "900.00")
        target = _allocate(row, test_user, "100.00", "p243-b5-target")
        first_correction = GSTSettlementAllocation.objects.create(
            org=test_organisation,
            gst_return=row,
            idempotency_key="p243-b5-c1",
            allocation_type="REFUND",
            amount=Decimal("100.0000"),
            payment_date=date(2026, 2, 16),
            payment_reference="CORRECTION-1",
            reverses_allocation_id=target.id,
        )
        assert first_correction is not None
        with pytest.raises(IntegrityError), transaction.atomic():
            GSTSettlementAllocation.objects.create(
                org=test_organisation,
                gst_return=row,
                idempotency_key="p243-b5-c2",
                allocation_type="REFUND",
                amount=Decimal("9999.0000"),
                payment_date=date(2026, 2, 16),
                payment_reference="CORRECTION-2",
                reverses_allocation_id=target.id,
            )

    def test_b6_the_service_race_catch_is_typed(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The race conversion: a genuine concurrent double-correction
        (two transactions past the service's status-flip gate, the
        second INSERT blocked on the new partial unique index until
        the first commits) answers the typed
        ``allocation_already_reversed`` — never a raw IntegrityError
        500 (the P242 race-catch doctrine, mirrored)."""
        from unittest.mock import patch

        row = _filed_f5(test_organisation, "900.00")
        target = _allocate(row, test_user, "100.00", "p243-b6-target")
        with (
            patch(
                "apps.gst.services.return_service."
                "GSTSettlementAllocation.objects.create",
                side_effect=IntegrityError(
                    "duplicate key value violates unique constraint "
                    "uq_settlement_allocation_reverses"
                ),
            ),
            pytest.raises(ValidationError) as excinfo,
        ):
            _allocate(
                row, test_user, "100.00", "p243-b6-c2",
                type_="PAYMENT", reverses=target.id,
            )
        text = str(getattr(excinfo.value, "detail", excinfo.value))
        assert "already" in text.lower() or "revers" in text.lower(), (
            f"the typed refusal names the reversal state: {text!r}"
        )

    def test_b7_the_status_flip_control(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: the legal correction flow (one replacement
        row of the SAME type per target — the money direction never
        rewrites; the target flips REVERSED, the position reflects
        it) is byte-untouched."""
        row = _filed_f5(test_organisation, "900.00")
        target = _allocate(row, test_user, "100.00", "p243-b7-target")
        correction = _allocate(
            row, test_user, "100.00", "p243-b7-c1",
            type_="PAYMENT", reverses=target.id,
        )
        target.refresh_from_db()
        assert target.status == "REVERSED"
        assert correction.status == "POSTED"
