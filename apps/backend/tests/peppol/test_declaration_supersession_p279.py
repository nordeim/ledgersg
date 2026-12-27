"""P279 — the manual declaration's controlled supersession (report
2's LSG26-H06, the register's adjustment-posting row;
``docs/REMEDIATION_PLAN_2026-12-20_P279.md`` §1).

The finding: the P264 trigger refuses every UPDATE/DELETE on a
manual row and no supersede/reverse/withdraw route exists — a wrong
date, counterparty, amount, channel or evidence reference remains
permanently operative in the coverage position. The honest fix (the
schema rung v1.2.96 + the service + the read paths): the immutable
original keeps its evidence, the terminal SUPERSEDED state + the
supersession columns ride the one-shot carve-out, the successor row
carries the corrected content (``supersedes_declaration_id``), and
the position reads use only the effective successor while preserving
the entire chain.
"""

from __future__ import annotations

import os
from datetime import date
from typing import Any

import pytest
from django.db import IntegrityError, connection, transaction

from apps.core.models import Organisation
from apps.core.models.gst_return import GSTReturn
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import (
    CoverageError,
    coverage_position,
    supersede_declaration,
)

pytestmark = pytest.mark.django_db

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
        name=f"P279 Supersession Org {suffix}",
        legal_name=f"P279 Supersession {suffix} Pte Ltd",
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


def _make_manual_declaration(
    org: Organisation,
    ret: GSTReturn,
    ref: str,
    *,
    net: str = "100.0000",
) -> InvoiceNowCoverageDocument:
    return InvoiceNowCoverageDocument.objects.create(
        org=org,
        gst_return=ret,
        direction="OUTWARD",
        channel="NON_PEPPOL",
        document_type="INVOICE",
        document_ref=ref,
        document_date=date(2026, 1, 15),
        counterparty_name="P279 Original Co",
        supply_type="STANDARD_RATED",
        net_amount=net,
        gst_amount="9.0000",
        deadline=date(2026, 1, 31),
        is_manual=True,
    )


def _raw_flip(declaration_id: str, actor_id: str) -> None:
    """The one-shot supersession flip — the engine-level probe (the
    raw UPDATE inside a savepoint; the trigger's own carve decides)."""
    with (
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute(
            """
            UPDATE gst.invoicenow_coverage_document
            SET declaration_status = 'SUPERSEDED',
                supersession_reason = 'wrong counterparty (P279 probe)',
                superseded_at = now(),
                superseded_by_id = %s::uuid
            WHERE id = %s::uuid
            """,
            [actor_id, declaration_id],
        )


def _raw_flip_reason(declaration_id: str, actor_id: str, reason: str) -> None:
    """The supersession attempt with an explicit reason — the second-
    attempt probe (the one-shot rule)."""
    with (
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute(
            """
            UPDATE gst.invoicenow_coverage_document
            SET declaration_status = 'SUPERSEDED',
                supersession_reason = %s,
                superseded_at = now(),
                superseded_by_id = %s::uuid
            WHERE id = %s::uuid
            """,
            [reason, actor_id, declaration_id],
        )


class TestTheSupersessionStateMachine:
    """A1 — the one-shot terminal flip on the immutable original."""

    def test_a1_the_flip_moves_only_the_supersession_columns(
        self, test_user: Any
    ) -> None:
        org = _make_org("S01")
        ret = _make_return(org)
        row = _make_manual_declaration(org, ret, "INV-P279-1")

        _raw_flip(str(row.id), str(test_user.id))
        row.refresh_from_db()

        assert row.declaration_status == "SUPERSEDED"
        assert row.supersession_reason == "wrong counterparty (P279 probe)"
        assert row.superseded_at is not None
        assert str(row.superseded_by_id) == str(test_user.id)
        # the immutable original evidence is UNCHANGED
        assert row.document_ref == "INV-P279-1"
        assert str(row.net_amount) == "100.0000"
        assert row.counterparty_name == "P279 Original Co"

    def test_a2_the_flip_is_one_shot(self, test_user: Any) -> None:
        org = _make_org("S02")
        ret = _make_return(org)
        row = _make_manual_declaration(org, ret, "INV-P279-2")
        _raw_flip(str(row.id), str(test_user.id))

        # the second supersession attempt (new intent — a different
        # reason) must refuse: the one-shot carve demands
        # OLD.declaration_status = 'ACTIVE'
        with pytest.raises(Exception, match="immutable|manual"):
            _raw_flip_reason(
                str(row.id), str(test_user.id), "the second attempt"
            )

    def test_a3_the_flip_with_any_other_column_changed_refuses(
        self, test_user: Any
    ) -> None:
        org = _make_org("S03")
        ret = _make_return(org)
        row = _make_manual_declaration(org, ret, "INV-P279-3")

        with (
            pytest.raises(Exception, match="immutable|manual"), transaction.atomic(),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                """
                    UPDATE gst.invoicenow_coverage_document
                    SET declaration_status = 'SUPERSEDED',
                        supersession_reason = 'probe',
                        superseded_at = now(),
                        superseded_by_id = %s::uuid,
                        net_amount = 999.0000
                    WHERE id = %s::uuid
                    """,
                [str(test_user.id), str(row.id)],
            )

    def test_a4_the_partial_unique_key_frees_for_the_successor(
        self, test_user: Any
    ) -> None:
        """The unique key narrows to ACTIVE rows: the superseded
        original's key frees, so the corrected successor (the SAME
        ref — a same-key correction) inserts clean; a SECOND active
        row on the same key still refuses."""
        org = _make_org("S04")
        ret = _make_return(org)
        original = _make_manual_declaration(org, ret, "INV-P279-4")
        _raw_flip(str(original.id), str(test_user.id))

        # the successor: the SAME key, the corrected content
        successor = InvoiceNowCoverageDocument.objects.create(
            org=org,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="INV-P279-4",
            document_date=date(2026, 1, 15),
            counterparty_name="P279 Corrected Co",
            supply_type="STANDARD_RATED",
            net_amount="100.0000",
            gst_amount="9.0000",
            deadline=date(2026, 1, 31),
            is_manual=True,
            supersedes_declaration_id=original.id,
        )
        assert successor.declaration_status == "ACTIVE"

        # but TWO ACTIVE rows on one key still refuse (the partial
        # unique holds)
        with pytest.raises(IntegrityError):
            InvoiceNowCoverageDocument.objects.create(
                org=org,
                gst_return=ret,
                direction="OUTWARD",
                channel="NON_PEPPOL",
                document_type="INVOICE",
                document_ref="INV-P279-4",
                document_date=date(2026, 1, 15),
                counterparty_name="P279 Duplicate Co",
                supply_type="STANDARD_RATED",
                net_amount="1.0000",
                gst_amount="0.0900",
                deadline=date(2026, 1, 31),
                is_manual=True,
            )

    def test_a5_the_delete_stays_absolute_on_manual_rows(
        self, test_user: Any
    ) -> None:
        """The chain never deletes (the P278 retention doctrine): even
        a SUPERSEDED manual row refuses DELETE — the superseded
        original is the five-year evidence."""
        org = _make_org("S05")
        ret = _make_return(org)
        row = _make_manual_declaration(org, ret, "INV-P279-5")
        _raw_flip(str(row.id), str(test_user.id))
        # even a SUPERSEDED manual row refuses DELETE — the superseded
        # original is the five-year evidence (the P264/P278 doctrine)
        with (
            pytest.raises(Exception, match="append-only|manual"), transaction.atomic(),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "DELETE FROM gst.invoicenow_coverage_document "
                "WHERE id = %s::uuid",
                [str(row.id)],
            )

    def test_a6_the_chain_is_queryable_and_preserved(
        self, test_user: Any
    ) -> None:
        """The successor points back at the original; the chain stays
        queryable for the evidence retention (the five-year read
        side)."""
        org = _make_org("S06")
        ret = _make_return(org)
        original = _make_manual_declaration(org, ret, "INV-P279-6")
        _raw_flip(str(original.id), str(test_user.id))
        successor = InvoiceNowCoverageDocument.objects.create(
            org=org,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="INV-P279-6",
            document_date=date(2026, 1, 15),
            counterparty_name="P279 Chain Co",
            supply_type="STANDARD_RATED",
            net_amount="100.0000",
            gst_amount="9.0000",
            deadline=date(2026, 1, 31),
            is_manual=True,
            supersedes_declaration_id=original.id,
        )
        chain_row = InvoiceNowCoverageDocument.objects.filter(
            supersedes_declaration_id=original.id
        ).first()
        assert chain_row is not None
        assert chain_row.id == successor.id
        original.refresh_from_db()
        assert original.declaration_status == "SUPERSEDED"
        # the original's evidence content is intact (immutable)
        assert original.counterparty_name == "P279 Original Co"


def _corrected_payload(reason: str) -> dict[str, object]:
    """The successor's corrected content — the same-ref correction
    (the wrong counterparty finding's own shape)."""
    return {
        "direction": "OUTWARD",
        "channel": "NON_PEPPOL",
        "document_type": "INVOICE",
        "document_ref": "INV-P279-B1",
        "document_date": "2026-01-15",
        "counterparty_name": "P279 Corrected Co",
        "counterparty_uen": "",
        "supply_type": "STANDARD_RATED",
        "net_amount": "100.0000",
        "gst_amount": "9.0000",
        "supersession_reason": reason,
    }


class TestTheCorrectionTransaction:
    """B1/B2 — the service: the successor + the audited flip, the
    typed refusals, the all-or-nothing transaction."""

    def test_b1_the_correction_lands_the_successor_and_the_audit(
        self, test_user: Any
    ) -> None:
        org = _make_org("B01")
        ret = _make_return(org)
        original = _make_manual_declaration(org, ret, "INV-P279-B1")

        successor = supersede_declaration(
            org=org,
            declaration_id=original.id,
            payload=_corrected_payload("wrong counterparty (B1)"),
            user=test_user,
        )

        assert successor.supersedes_declaration_id == original.id
        assert successor.declaration_status == "ACTIVE"
        assert successor.counterparty_name == "P279 Corrected Co"
        original.refresh_from_db()
        assert original.declaration_status == "SUPERSEDED"
        assert original.supersession_reason == "wrong counterparty (B1)"
        # the immutable original's content is UNCHANGED
        assert original.counterparty_name == "P279 Original Co"

        # the audit-critical correction row (the VOID word — the
        # vocabulary's own; the old_data carries the original's
        # identity, the new_data the reason + the successor)
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT old_data, new_data FROM audit.event_log "
                "WHERE action = 'VOID' "
                "AND entity_table = 'invoicenow_coverage_document' "
                "AND entity_id = %s::uuid",
                [str(original.id)],
            )
            row = cursor.fetchone()
        assert row is not None, "the audit row must land with the correction"
        import json

        def _as_obj(value: object) -> dict[str, Any]:
            if isinstance(value, dict):
                return value
            assert isinstance(value, str)
            return dict(json.loads(value))

        old_data, new_data = (_as_obj(v) for v in row)
        assert old_data["operation"] == "COVERAGE_DECLARATION_SUPERSEDED"
        assert old_data["document_ref"] == "INV-P279-B1"
        assert new_data["supersession_reason"] == "wrong counterparty (B1)"
        assert new_data["successor_declaration_id"] == str(successor.id)

    def test_b2_the_typed_refusals(self, test_user: Any) -> None:
        org = _make_org("B02")
        ret = _make_return(org)
        original = _make_manual_declaration(org, ret, "INV-P279-B2")

        # a non-manual row refuses (the source-linked rows are the
        # build's own)
        from apps.peppol.models import InvoiceNowCoverageDocument as C

        source_linked = C.objects.create(
            org=org, gst_return=ret, direction="OUTWARD",
            channel="PEPPOL", document_type="INVOICE",
            document_ref="INV-P279-B2S", document_date=date(2026, 1, 16),
            counterparty_name="P279 Source Co",
            supply_type="STANDARD_RATED", deadline=date(2026, 1, 31),
            is_manual=False,
        )
        with pytest.raises(CoverageError, match="manual declaration"):
            supersede_declaration(
                org=org, declaration_id=source_linked.id,
                payload=_corrected_payload("probe"), user=test_user,
            )

        # a missing reason refuses
        with pytest.raises(CoverageError, match="reason"):
            supersede_declaration(
                org=org, declaration_id=original.id,
                payload={
                    k: v for k, v in _corrected_payload("x").items()
                    if k != "supersession_reason"
                },
                user=test_user,
            )

        # a cross-org declaration reads exactly like a missing one
        other_org = _make_org("X02")
        with pytest.raises(CoverageError, match="not found"):
            supersede_declaration(
                org=other_org, declaration_id=original.id,
                payload=_corrected_payload("probe"), user=test_user,
            )

        # the already-superseded refusal (the chain is terminal)
        supersede_declaration(
            org=org, declaration_id=original.id,
            payload=_corrected_payload("the first correction"),
            user=test_user,
        )
        original.refresh_from_db()
        with pytest.raises(CoverageError, match="already superseded"):
            supersede_declaration(
                org=org, declaration_id=original.id,
                payload=_corrected_payload("the second attempt"),
                user=test_user,
            )

    def test_b3_the_failed_correction_rolls_back_entirely(
        self, test_user: Any
    ) -> None:
        """The all-or-nothing correction: a successor that cannot
        validate leaves the original ACTIVE (no half-correction)."""
        org = _make_org("B03")
        ret = _make_return(org)
        original = _make_manual_declaration(org, ret, "INV-P279-B3")

        with pytest.raises(CoverageError):
            supersede_declaration(
                org=org,
                declaration_id=original.id,
                payload={**_corrected_payload("probe"),
                         "net_amount": "not-a-number"},
                user=test_user,
            )
        original.refresh_from_db()
        assert original.declaration_status == "ACTIVE"
        assert original.superseded_at is None


class TestTheSupersedeEndpoint:
    """B4 — the API route: the correction over HTTP + the 404/400
    mapping."""

    def test_b4_the_endpoint_supersedes_and_maps_the_refusals(
        self, test_organisation: Any, auth_client: Any, test_user: Any
    ) -> None:
        from django.db import connection

        ret = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
        )
        original = InvoiceNowCoverageDocument.objects.create(
            org=test_organisation,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="INV-P279-B4",
            document_date=date(2026, 1, 15),
            counterparty_name="P279 API Original Co",
            supply_type="STANDARD_RATED",
            net_amount="100.0000",
            gst_amount="9.0000",
            deadline=date(2026, 1, 31),
            is_manual=True,
        )

        resp = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/"
            f"{original.id}/supersede/",
            data=_corrected_payload("wrong counterparty (B4)"),
            format="json",
        )
        assert resp.status_code == 200, resp.content
        body = resp.json()
        successor_id = body.get("successor_declaration_id")
        assert successor_id
        assert body.get("supersedes_declaration_id") == str(original.id)

        original.refresh_from_db()
        assert original.declaration_status == "SUPERSEDED"
        assert (
            InvoiceNowCoverageDocument.objects.filter(
                id=successor_id, declaration_status="ACTIVE"
            ).exists()
        )

        # the cross-org 404 (the tenant isolation reads exactly like a
        # miss) + the already-superseded 400
        resp2 = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/"
            f"00000000-0000-0000-0000-000000000000/supersede/",
            data=_corrected_payload("probe"),
            format="json",
        )
        assert resp2.status_code == 404, resp2.content

        resp3 = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/"
            f"{original.id}/supersede/",
            data=_corrected_payload("the second attempt"),
            format="json",
        )
        assert resp3.status_code == 400, resp3.content
        assert resp3.json()["error"]["code"] == "coverage_already_superseded"
        # a lint-quiet close of the unused connection import shape
        assert connection is not None


class TestThePositionReads:
    """C1 — only the effective successor counts toward the position."""

    def test_c1_the_position_excludes_the_superseded_chain(
        self, test_user: Any
    ) -> None:
        org = _make_org("C01")
        ret = _make_return(org)
        original = _make_manual_declaration(org, ret, "INV-P279-C1")

        # before: exactly one effective row
        position_before = coverage_position(org=org, gst_return=ret)
        before_refs = [
            r["document_ref"] for r in position_before["rows"]
        ]
        assert before_refs.count("INV-P279-C1") == 1

        supersede_declaration(
            org=org, declaration_id=original.id,
            payload={
                **_corrected_payload("wrong date (C1)"),
                "document_ref": "INV-P279-C1",
            },
            user=test_user,
        )

        # after: STILL exactly one effective row for the key (the
        # successor) — the superseded original never counts
        position_after = coverage_position(org=org, gst_return=ret)
        refs = [r["document_ref"] for r in position_after["rows"]]
        assert refs.count("INV-P279-C1") == 1
        statuses = {
            r["document_ref"]: r.get("counterparty_name")
            for r in position_after["rows"]
        }
        assert statuses.get("INV-P279-C1") not in (
            "P279 Original Co",
        ), "the superseded original must not appear in the position"
