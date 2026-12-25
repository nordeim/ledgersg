"""P258 Wave B — the DB-level settlement backstops (report 5's
LSG21-H04 / report 2's composite-key ask; the P257 plan's REGISTERED
follow-on).

**Validated at source:** `gst.settlement_allocation`'s three evidence
columns were single-column FKs (`linked_payment_id →
banking.payment(id)` etc.) — an org-A payment could be linked onto an
org-B allocation at the direct-SQL boundary (the service layer
validates org match; the DB did not — the audits' "DB correction
invariants equivalent to service checks" row).

The fix: the composite-FK backstop — the evidence columns become
org-scoped: `FOREIGN KEY (org_id, linked_payment_id) REFERENCES
banking.payment(org_id, id)` (the parents carry org_id; the
UNIQUE (org_id, id) rides each parent). The cross-tenant link now
refuses at the DB boundary (23503-class), the same-org link lands.

Rows:
- b1  the cross-tenant evidence link refuses at the SQL boundary
      (org B's allocation + org A's payment → the FK refusal).
- b2  the same-org evidence link still lands (the honest path).
- b3  the fresh schema carries the composite FKs (the constraint
      shapes the census family reads — the three parents' UNIQUE
      (org_id, id) + the composite FKs; the census count stays
      48/157 — the FK constraints swap shape, no new objects).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db

BOX_FIELDS = {
    "box1_std_rated_supplies": Decimal("0"),
    "box2_zero_rated_supplies": Decimal("0"),
    "box3_exempt_supplies": Decimal("0"),
    "box4_total_supplies": Decimal("0"),
    "box5_total_taxable_purchases": Decimal("0"),
    "box6_output_tax": Decimal("0"),
    "box7_input_tax_claimable": Decimal("0"),
    "box8_net_gst": Decimal("0"),
    "box9_imports_under_schemes": Decimal("0"),
}


def _filed_return(org: Organisation) -> GSTReturn:
    from datetime import date

    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 10, 1),
        period_end=date(2026, 12, 31),
        filing_due_date=date(2027, 1, 31),
        status="FILED",
        **BOX_FIELDS,
    )


def _payment(org: Organisation) -> Any:
    import uuid as _uuid

    from django.utils import timezone as _tz

    from apps.core.models import Account, BankAccount, Contact, Payment

    contact = Contact.objects.create(
        org=org, contact_type="CUSTOMER", name=f"Pay-{org.id.hex[:6]}", uen=""
    )
    gl = Account.objects.create(
        id=_uuid.uuid4(),
        org=org,
        code=f"{int(_uuid.uuid4().hex[:7], 16):08d}",
        name=f"Bank GL {_uuid.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    account = BankAccount.objects.create(
        id=_uuid.uuid4(),
        org=org,
        account_name=f"Ops {_uuid.uuid4().hex[:6]}",
        bank_name="DBS",
        account_number=_uuid.uuid4().hex[:10].upper(),
        currency="SGD",
        gl_account=gl,
    )
    return Payment.objects.create(
        id=_uuid.uuid4(),
        org=org,
        payment_type="RECEIVED",
        payment_number=f"PAY-{_uuid.uuid4().hex[:8].upper()}",
        payment_date=_tz.localdate(),
        currency="SGD",
        amount=Decimal("100.00"),
        base_amount=Decimal("100.00"),
        contact=contact,
        bank_account=account,
    )


class TestSettlementCompositeBackstopP258:
    """The composite-FK evidence backstop at the SQL boundary."""

    def test_b1_cross_tenant_evidence_refuses(
        self, test_organisation: Organisation
    ) -> None:
        import uuid as _uuid

        second_organisation = Organisation.objects.create(
            name=f"P258 Other {_uuid.uuid4().hex[:6]}",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
        )
        """Org B's allocation cannot link org A's payment: the
        composite FK (org_id, linked_payment_id) refuses the
        cross-tenant evidence at the DB boundary (23503-class)."""
        from django.db import IntegrityError, connections


        ret_b = _filed_return(second_organisation)
        pay_b = _payment(second_organisation)  # org B's own payment
        pay_a = _payment(test_organisation)  # org A's payment

        # the honest setup: org B's allocation links org B's payment
        # (the same-org arm — lands)
        with connections["default"].cursor() as cur:
            cur.execute(
                """
                INSERT INTO gst.settlement_allocation
                    (id, org_id, return_id, allocation_type, amount,
                     payment_date, payment_reference, status,
                     idempotency_key, linked_payment_id)
                VALUES (gen_random_uuid(), %s, %s, 'PAYMENT', 100.00,
                        CURRENT_DATE, 'P258-B1', 'POSTED',
                        'P258-B1', %s)
                """,
                [str(second_organisation.id), str(ret_b.id), str(pay_b.id)],
            )
        # the cross-tenant row: org B's SECOND allocation tries to
        # link ORG A's payment — the composite FK (org_id,
        # linked_payment_id) refuses at the DB boundary
        with (
            pytest.raises(IntegrityError) as raised,
            connections["default"].cursor() as cur,
        ):
            cur.execute(
                """
                INSERT INTO gst.settlement_allocation
                    (id, org_id, return_id, allocation_type, amount,
                     payment_date, payment_reference, status,
                     idempotency_key, linked_payment_id)
                VALUES (gen_random_uuid(), %s, %s, 'PAYMENT', 50.00,
                        CURRENT_DATE, 'P258-B1-2', 'POSTED',
                        'P258-B1-2', %s)
                """,
                [str(second_organisation.id), str(ret_b.id), str(pay_a.id)],
            )
        assert "settlement_allocation_linked_payment_composite_fkey" in str(
            raised.value
        ), (
            "P258 b1: the refusal must be the composite FK's own "
            f"org-scope violation; got {raised.value!r}"
        )

    def test_b2_same_org_evidence_lands(
        self, test_organisation: Organisation
    ) -> None:
        """The honest path: org A's allocation links org A's payment
        through the direct-SQL boundary (the composite FK's matching
        arm)."""
        from django.db import connections

        ret = _filed_return(test_organisation)
        pay = _payment(test_organisation)

        with connections["default"].cursor() as cur:
            cur.execute(
                """
                INSERT INTO gst.settlement_allocation
                    (id, org_id, return_id, allocation_type, amount,
                     payment_date, payment_reference, status,
                    idempotency_key, linked_payment_id)
                VALUES (gen_random_uuid(), %s, %s, 'PAYMENT', 100.00,
                        CURRENT_DATE, 'P258-B2', 'POSTED',
                        'P258-B2', %s)
                """,
                [str(test_organisation.id), str(ret.id), str(pay.id)],
            )
        with connections["default"].cursor() as cur:
            cur.execute(
                "SELECT linked_payment_id FROM gst.settlement_allocation "
                "WHERE payment_reference = 'P258-B2'"
            )
            row = cur.fetchone()
        assert row is not None and str(row[0]) == str(pay.id), (
            "P258 b2: the same-org evidence link must land through the "
            "direct-SQL boundary"
        )

    def test_b3_the_fresh_schema_carries_the_composite_fks(
        self,
    ) -> None:
        """The schema's settlement evidence columns are the
        composite shape: the FK references (org_id,
        linked_payment_id) against the parents' (org_id, id) — the
        constraint census the p213 family reads (the count stays
        48/157: the FK constraints swap shape, no new objects)."""
        from django.db import connections

        with connections["default"].cursor() as cur:
            cur.execute(
                """
                SELECT pg_get_constraintdef(c.oid)
                FROM pg_constraint c
                JOIN pg_class t ON t.oid = c.conrelid
                JOIN pg_namespace n ON n.oid = t.relnamespace
                WHERE n.nspname = 'gst' AND t.relname = 'settlement_allocation'
                  AND c.contype = 'f'
                  AND EXISTS (
                      SELECT 1 FROM pg_attribute a
                      WHERE a.attrelid = t.oid AND a.attnum = ANY(c.conkey)
                        AND a.attname IN ('linked_payment_id',
                                          'linked_bank_transaction_id',
                                          'linked_journal_entry_id'))
                ORDER BY c.conname
                """
            )
            defs = [r[0] for r in cur.fetchall()]
        composite = [d for d in defs if "org_id" in d and "linked_" in d]
        assert len(composite) == 3, (
            f"P258 b3: the three evidence FKs must be the composite "
            f"(org_id, linked_*) shape; found {len(composite)} of "
            f"{len(defs)}: {defs}"
        )
