"""P347 (12-31_2 M-05): the ORM mirrors the DDL's FK delete actions.

Six model FKs declared ``on_delete=CASCADE`` where the DDL declares a
bare ``REFERENCES ... (id)`` — NO ACTION (``document_line.account_id``
and ``tax_code_id``, ``journal.entry fiscal_year_id`` / ``fiscal_period_id``
/ ``posted_by``, ``journal.line account_id``): a Django collector over
those sites would plan child deletions the schema never sanctioned —
the P81 audit-event-log class, six sites later. The DDL is the truth
(SQL-First); the models are unmanaged mirrors, so the MODEL moves.

The gate reads the LIVE ``pg_constraint.confdeltype`` for the eight
columns the report named and pins the model's ``on_delete`` mirror:
``a`` (NO ACTION) -> ``DO_NOTHING``, ``c`` -> ``CASCADE``,
``r`` -> ``PROTECT``, ``n`` -> ``SET_NULL``. Composite org-scoped FKs
on the same columns are included by the ``attnum = ANY(conkey)`` join —
every constraint touching the column must agree, or the gate fails.
"""

from __future__ import annotations

from typing import Any

import pytest
from django.db import connection
from django.db import models as dj

from apps.core.models import (
    ConsentRecord,
    InvoiceLine,
    JournalEntry,
    JournalLine,
    ReminderDelivery,
)

ACTION_TO_ON_DELETE: dict[str, Any] = {
    "a": dj.DO_NOTHING,
    "c": dj.CASCADE,
    # P348/B3: confdeltype 'r' is SQL RESTRICT (Django RESTRICT) — the
    # pre-P348 'r' → PROTECT was a latent bug none of this file's eight
    # rows ever exercised (none carries an 'r'); corrected in step with
    # the P348 whole-tree gate (tests/security/test_fk_action_tree_parity_p348.py).
    "r": dj.RESTRICT,
    "n": dj.SET_NULL,
    "d": dj.SET_DEFAULT,
}

CASES = [
    ("invoicing", "document_line", "account_id", "account", InvoiceLine),
    ("invoicing", "document_line", "tax_code_id", "tax_code", InvoiceLine),
    ("journal", "entry", "fiscal_year_id", "fiscal_year", JournalEntry),
    ("journal", "entry", "fiscal_period_id", "fiscal_period", JournalEntry),
    ("journal", "entry", "posted_by", "posted_by", JournalEntry),
    ("journal", "line", "account_id", "account", JournalLine),
    ("core", "consent_record", "contact_id", "contact", ConsentRecord),
    ("gst", "reminder_delivery", "return_id", "return_obj", ReminderDelivery),
]


def _live_actions(schema: str, table: str, column: str) -> set[str]:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT DISTINCT c.confdeltype
            FROM pg_constraint c
            JOIN pg_class t ON t.oid = c.conrelid
            JOIN pg_namespace n ON n.oid = t.relnamespace
            JOIN pg_attribute a ON a.attrelid = t.oid AND a.attname = %s
            WHERE c.contype = 'f' AND n.nspname = %s AND t.relname = %s
              AND a.attnum = ANY(c.conkey)
            """,
            [column, schema, table],
        )
        return {str(row[0]) for row in cursor.fetchall()}


@pytest.mark.django_db
class TestFkActionParityP347:
    @pytest.mark.parametrize(
        ("schema", "table", "column", "field", "model"),
        CASES,
        ids=[
            "document_line-account",
            "document_line-tax_code",
            "entry-fiscal_year",
            "entry-fiscal_period",
            "entry-posted_by",
            "line-account",
            "consent_record-contact",
            "reminder_delivery-return",
        ],
    )
    def test_the_model_mirrors_the_ddl_delete_action(
        self, schema: str, table: str, column: str, field: str, model: Any
    ) -> None:
        actions = _live_actions(schema, table, column)
        assert actions, f"no FK constraint found for {schema}.{table}.{column}"
        assert len(actions) == 1, (
            f"conflicting FK delete actions for {schema}.{table}.{column}: {sorted(actions)}"
        )
        expected = ACTION_TO_ON_DELETE[actions.pop()]
        on_delete = model._meta.get_field(field).remote_field.on_delete
        assert on_delete is expected, (
            f"{model.__name__}.{field} must mirror the DDL's delete action "
            f"({expected.__name__ if hasattr(expected, '__name__') else expected})"
        )
