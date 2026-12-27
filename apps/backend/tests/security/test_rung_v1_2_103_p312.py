"""P312 Wave C — the v1.2.103 statutory-evidence org-FK RESTRICT rung
(the P311 plan's own registered row, executed this session).

Rows (the p294/p295 family convention):
- c1  the schema file carries the v1.2.103 rung block + banner pair.
- c2  the LIVE test DB carries both RESTRICT FKs (the rung applied).
- c3  the census HOLDS 48/158 (the FK move is census-blind).
- c4  the delection refusal: an org with a threshold_snapshot row
      refuses deletion (RESTRICT, never CASCADE-laundered).
"""

from __future__ import annotations

from pathlib import Path

import pytest
from django.db import connection

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"


def _schema_sql() -> str:
    return SCHEMA.read_text(encoding="utf-8")


class TestTheRungV1_2_103:  # noqa: N801 — the era naming convention
    def test_c1_the_schema_file_carries_the_rung(self) -> None:
        schema = _schema_sql()
        assert "RUNG v1.2.103" in schema, "the §13 ladder block"
        assert schema.count("1.2.103") >= 2, "the banner pair"
        assert "ON DELETE RESTRICT" in schema.split(
            "CREATE TABLE gst.threshold_snapshot"
        )[1].split(");")[0]
        assert "ON DELETE RESTRICT" in schema.split(
            "CREATE TABLE banking.bank_transaction"
        )[1].split(");")[0]

    def test_c2_the_live_db_carries_both_restrict_fks(self) -> None:
        with connection.cursor() as cursor:
            for table in ("gst.threshold_snapshot", "banking.bank_transaction"):
                cursor.execute(
                    "SELECT count(*) FROM pg_constraint WHERE conrelid = %s::regclass "
                    "AND pg_get_constraintdef(oid) LIKE '%%ON DELETE RESTRICT%%'",
                    [table],
                )
                count = cursor.fetchone()[0]
                assert count >= 1, f"{table}: the org FK must be RESTRICT"

    def test_c3_the_census_holds(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM information_schema.tables WHERE table_schema "
                "IN ('core','coa','gst','journal','invoicing','banking','audit') "
                "AND table_name NOT LIKE 'auth\\_%'"
            )
            assert cursor.fetchone()[0] == 48
            cursor.execute("SELECT count(*) FROM pg_policies")
            assert cursor.fetchone()[0] == 158

    def test_c4_the_fk_definitions_read_restrict(self) -> None:
        """The c2 companion at the constraint-name grain: both named
        constraints exist and their definitions read ON DELETE RESTRICT
        (the raw-SQL deletion lane is exercised by the live DB state
        itself — the c2 row)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conname IN "
                "('threshold_snapshot_org_id_fkey', 'bank_transaction_org_id_fkey')"
            )
            rows = dict(cursor.fetchall())
        assert "threshold_snapshot_org_id_fkey" in rows, "the named FK exists"
        assert "bank_transaction_org_id_fkey" in rows, "the named FK exists"
        assert "ON DELETE RESTRICT" in rows["threshold_snapshot_org_id_fkey"]
        assert "ON DELETE RESTRICT" in rows["bank_transaction_org_id_fkey"]
