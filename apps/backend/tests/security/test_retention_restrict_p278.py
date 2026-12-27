"""P278 Wave A — the statutory evidence chain's retention hardening
(report 2's LSG26-M05, the P277 register's retention/cascade row;
``docs/REMEDIATION_PLAN_2026-12-20_P278.md`` §1 A).

The finding: the statutory families carry ``ON DELETE CASCADE`` FKs
while IRAS requires the records to survive at least five years
(including after cessation) — a single ``DELETE FROM
core.organisation`` (or a parent row's deletion) erases the entire
evidence chain. The honest hardening (schema rung v1.2.96): the
statutory families' org/parent FKs flip CASCADE → RESTRICT — an org
with live statutory records refuses deletion; the archived-org path
(``is_active=False``) is the existing, honest cessation handling.
"""

from __future__ import annotations

import os
from datetime import date
from typing import Any

import psycopg
import pytest
from django.db import IntegrityError, connection, transaction

from apps.core.models import Contact, Organisation
from apps.core.models.gst_return import GSTReturn
from apps.core.models.retained_asset import RetainedAsset
from apps.peppol.models import (
    InvoiceNowCoverageDocument,
    PeppolTransmissionLog,
)

_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")
_PG_TEST_PORT = os.environ.get("TEST_PG_PORT", "5432")

APP_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)


def _db_name() -> str:
    return os.environ.get("DB_NAME", "test_ledgersg_dev")


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P278 Retention Org {suffix}",
        legal_name=f"P278 Retention {suffix} Pte Ltd",
        uen=f"202619{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"M9{suffix[:7]}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
    )


def _make_coverage_row(
    org: Organisation, ret: GSTReturn, ref: str
) -> InvoiceNowCoverageDocument:
    return InvoiceNowCoverageDocument.objects.create(
        org=org,
        gst_return=ret,
        direction="OUTWARD",
        channel="NON_PEPPOL",
        document_type="INVOICE",
        document_ref=ref,
        document_date=date(2026, 1, 15),
        counterparty_name="P278 Co",
        supply_type="STANDARD_RATED",
        deadline=date(2026, 1, 31),
    )


def _make_document_row(org: Organisation) -> str:
    """A minimal invoicing.document via raw SQL (the P277 lane's
    INSERT idiom — the allocation CHECK demands a status) — returns
    the document's id for the transmission log's raw UUID column."""
    contact = Contact.objects.create(
        org=org, contact_type="CUSTOMER", name="P278 Doc Co",
        email="doc@p278.test",
    )
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO invoicing.document (
                id, org_id, document_type, document_number,
                document_date, contact_id, status
            ) VALUES (
                gen_random_uuid(), %s::uuid, 'SALES_INVOICE',
                'INV-P278-' || floor(random() * 1000000)::text,
                '2026-01-15', %s::uuid, 'SENT'
            )
            RETURNING id
            """,
            [str(org.id), str(contact.id)],
        )
        row = cursor.fetchone()
    assert row is not None
    return str(row[0])


def _raw_delete(table: str, pk: str) -> None:
    """The deletion attempt rides RAW SQL inside a SAVEPOINT — the
    honest engine-level probe (Django's collector walks the model
    graph, not the engine's own FK actions); the savepoint confines
    the abort so the caller's follow-up asserts stay runnable."""
    with (
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute(f'DELETE FROM {table} WHERE id = %s', [pk])  # noqa: S608 — a literal table string in this module's own source


@pytest.mark.django_db
class TestTheRetentionRestricts:
    """A1 — the statutory families refuse the cascade deletion (the
    five-year evidence retention)."""

    def test_a1_the_org_with_a_filed_return_refuses_deletion(self) -> None:
        org = _make_org("R01")
        ret = _make_return(org)
        with pytest.raises(IntegrityError) as excinfo:
            _raw_delete("core.organisation", str(org.id))
        assert "return_org_id_fkey" in str(excinfo.value) or (
            "restrict" in str(excinfo.value).lower()
        ), (
            "the org with a live statutory return must REFUSE deletion "
            "(the RESTRICT raise names the return FK — the five-year "
            "evidence retention)"
        )
        assert GSTReturn.objects.filter(id=ret.id).exists(), (
            "the return row SURVIVES the refused deletion attempt"
        )

    def test_a2_the_org_with_a_coverage_document_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("C02")
        ret = _make_return(org)
        _make_coverage_row(org, ret, "INV-P278-C1")
        with pytest.raises(IntegrityError):
            _raw_delete("core.organisation", str(org.id))

    def test_a3_the_org_with_a_transmission_log_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("T03")
        document_id = _make_document_row(org)
        PeppolTransmissionLog.objects.create(
            org=org, document_id=document_id, status="DELIVERED",
        )
        with pytest.raises(IntegrityError):
            _raw_delete("core.organisation", str(org.id))

    def test_a4_the_org_with_a_retained_asset_refuses_deletion(self) -> None:
        org = _make_org("A04")
        ret = _make_return(org)
        RetainedAsset.objects.create(
            org=org,
            return_obj=ret,
            description="P278 probe",
            open_market_value="100.00",
            input_tax_claimed=False,
            going_concern_transfer=False,
            acquired_as_going_concern=False,
            source_document_ref="INV-P278-RA",
        )
        with pytest.raises(IntegrityError):
            _raw_delete("core.organisation", str(org.id))

    def test_a5_the_statutory_clean_org_deletes_clean(self) -> None:
        """The RESTRICT guard only bites when statutory records exist:
        an org with NONE still deletes — the non-statutory cascade is
        unchanged."""
        org = _make_org("K05")
        _raw_delete("core.organisation", str(org.id))
        assert not Organisation.objects.filter(id=org.id).exists()

    def test_a6_the_document_with_a_transmission_log_refuses_deletion(
        self,
    ) -> None:
        """The statutory PARENT refuses too: deleting the document
        (the evidence's own parent) with a live transmission log is
        refused — the chain is only as protected as its weakest
        parent."""
        org = _make_org("D06")
        document_id = _make_document_row(org)
        PeppolTransmissionLog.objects.create(
            org=org, document_id=document_id, status="DELIVERED",
        )
        with pytest.raises(IntegrityError):
            _raw_delete("invoicing.document", document_id)

    def test_a7_the_return_with_a_coverage_row_refuses_deletion(self) -> None:
        org = _make_org("V07")
        ret = _make_return(org)
        _make_coverage_row(org, ret, "INV-P278-C2")
        with pytest.raises(IntegrityError):
            _raw_delete('gst."return"', str(ret.id))


@pytest.mark.django_db(transaction=True)
class TestTheArchivedOrgsReadSide:

    @pytest.fixture(autouse=True)
    def _cleanup_the_committed_world(self) -> Any:
        """transaction=True (real commits) + the SQL-first unmanaged
        models: this module owns its cleanup (the P179 idiom) — the
        return first (the rung's own RESTRICT refuses the org delete
        while the statutory row lives), then the org."""
        yield
        from django.db import connection as dj_connection

        with dj_connection.cursor() as cursor:
            cursor.execute("SET session_replication_role = replica")
            cursor.execute(
                'DELETE FROM gst."return" WHERE org_id IN '
                "(SELECT id FROM core.organisation "
                "WHERE uen = '202619Z08G')"
            )
            cursor.execute(
                "DELETE FROM core.organisation WHERE uen = '202619Z08G'"
            )
            cursor.execute("SET session_replication_role = DEFAULT")
    """A8 — the five-year doctrine's read arm: the archived org
    (``is_active=False``, the honest cessation path) keeps its
    statutory records readable through the RLS window (the app-role
    probe, the P277 lane's two-connection idiom)."""

    def test_a8_the_archived_org_keeps_its_records_readable(
        self, test_user: Any
    ) -> None:
        org = _make_org("Z08")
        ret = _make_return(org)
        org.is_active = False
        org.save(update_fields=["is_active"])

        with (
            psycopg.connect(APP_DSN.format(db=_db_name())) as conn,
            conn.cursor() as cur,
        ):
            cur.execute(
                "SELECT set_config('app.current_org_id', %s, true)",
                (str(org.id),),
            )
            cur.execute(
                'SELECT count(*) FROM gst."return" WHERE id = %s::uuid',
                (str(ret.id),),
            )
            row = cur.fetchone()
        assert row is not None and int(row[0]) == 1, (
            "the archived org's statutory return stays READABLE through "
            "the tenant window (the five-year retention's read side — "
            "cessation archives, never erases)"
        )
