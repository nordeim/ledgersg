"""P283 Wave A — the retention-aware archival serialization (report
2's LSG26-M05's missing arm: "retention-aware archival";
``docs/REMEDIATION_PLAN_2026-12-21_P283.md`` §1).

The PDPA export convention is the template (``pdpa_service.py``'s
own ``_INTEGRITY_ALGORITHM``/``_canonical_subjects_json``/
``_digest_subjects``): the canonical JSON (sorted keys, the
deterministic separators) + the SHA-256 digest riding the audit row
— the append-only trail IS the tamper evidence. The archive is the
purged evidence's warm-storage tier: the return + its return-bound
statutory children, read from the LIVE rows BEFORE any delete
(never a post-hoc reconstruction), in a self-describing envelope.
"""

from __future__ import annotations

import hashlib
import json
from datetime import date
from typing import Any

import pytest

from apps.core.models import Organisation
from apps.core.models.gst_return import GSTReturn

pytestmark = pytest.mark.django_db


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P283 Archive Org {suffix}",
        legal_name=f"P283 Archive {suffix} Pte Ltd",
        uen=f"202624{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"A9{suffix[:7]}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(org: Organisation) -> GSTReturn:
    """A FILED return whose floor has run out (2019 + 5 = 2024)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2019, 1, 1),
        period_end=date(2019, 1, 31),
        filing_due_date=date(2019, 2, 28),
        status="FILED",
        box1_std_rated_supplies="10000.0000",
        box4_total_supplies="10000.0000",
        box6_output_tax="900.0000",
        box8_net_gst="900.0000",
        box18_net_gst_copy="900.0000",
        box20_total_tax="900.0000",
    )


def _make_children(org: Organisation, ret: GSTReturn) -> None:
    from apps.core.models.retained_asset import RetainedAsset
    from apps.core.models.settlement_allocation import (
        GSTSettlementAllocation,
    )
    from apps.peppol.models import InvoiceNowCoverageDocument

    InvoiceNowCoverageDocument.objects.create(
        org=org,
        gst_return=ret,
        direction="OUTWARD",
        channel="NON_PEPPOL",
        document_type="INVOICE",
        document_ref="INV-P283-ARC",
        document_date=date(2019, 1, 15),
        counterparty_name="P283 Archive Co",
        supply_type="STANDARD_RATED",
        deadline=date(2019, 1, 31),
    )
    GSTSettlementAllocation.objects.create(
        org=org,
        gst_return=ret,
        idempotency_key="p283-archive",
        allocation_type="PAYMENT",
        amount="10000.0000",
        payment_date=date(2019, 2, 15),
        payment_reference="GIRO-P283",
    )
    RetainedAsset.objects.create(
        org=org,
        return_obj=ret,
        description="P283 archive probe",
        open_market_value="500.00",
        input_tax_claimed=False,
        going_concern_transfer=False,
        acquired_as_going_concern=False,
        source_document_ref="INV-P283-ARC-RA",
    )


def _canonical(doc: Any) -> str:
    return json.dumps(
        doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )


class TestTheArchiveDocument:
    def test_a1_the_children_ride_the_archive(self) -> None:
        from apps.core.services import retention_service

        org = _make_org("C01")
        ret = _make_return(org)
        _make_children(org, ret)
        doc = retention_service.archive_return(ret, as_user=None)
        assert doc["return"]["id"] == str(ret.id)
        assert doc["return"]["box1_std_rated_supplies"] == "10000.0000"
        assert len(doc["coverage_documents"]) == 1
        assert doc["coverage_documents"][0]["document_ref"] == "INV-P283-ARC"
        assert len(doc["settlement_allocations"]) == 1
        assert doc["settlement_allocations"][0]["idempotency_key"] == (
            "p283-archive"
        )
        assert len(doc["retained_assets"]) == 1
        assert doc["retained_assets"][0]["open_market_value"] == (
            "500.0000"
        )

    def test_a2_the_digest_is_re_derivable(self) -> None:
        from apps.core.services import retention_service

        org = _make_org("D02")
        ret = _make_return(org)
        _make_children(org, ret)
        doc, digest = retention_service.archive_document_and_digest(
            ret, as_user=None
        )
        # the receiver re-derives: the evidence's canonical JSON
        # (the document minus the volatile envelope fields — the
        # same two keys the service strips)
        basis = {
            key: value
            for key, value in doc.items()
            if key not in ("archived_at", "archived_by")
        }
        assert (
            hashlib.sha256(_canonical(basis).encode("utf-8")).hexdigest()
            == digest
        )
        # the digest is stable across calls (the canonical form is
        # deterministic — the same evidence always digests the same)
        _, digest2 = retention_service.archive_document_and_digest(
            ret, as_user=None
        )
        assert digest == digest2

    def test_a3_the_envelope_is_self_describing(self) -> None:
        from apps.core.services import retention_service

        org = _make_org("E03")
        ret = _make_return(org)
        doc = retention_service.archive_return(ret, as_user=None)
        # P285/D4 (the field-census wave): the envelope self-describes
        # the contract — archive_version 2 (v1 archives stay readable:
        # completeness-unknown, never silently relabelled complete)
        assert doc["archive_version"] == 2
        assert doc["kind"] == "retention_archive"
        assert doc["schema_version"] == "1.2.97"  # P285 in-step (the RLS purge rung)
        assert doc["org_id"] == str(org.id)
        assert doc["return_id"] == str(ret.id)
        assert doc["period_start"] == "2019-01-01"
        assert doc["period_end"] == "2019-01-31"
        assert "archived_at" in doc
        assert doc["integrity_algorithm"] == "sha256"

    def test_a4_the_live_read_never_a_reconstruction(self) -> None:
        """The children are read BEFORE the purge (the serialization
        is of the live evidence); the archive of a purged return's
        children is empty-but-honest (the caller purged first — the
        service never invents rows)."""
        from apps.core.services import retention_service

        org = _make_org("L04")
        ret = _make_return(org)
        _make_children(org, ret)
        doc = retention_service.archive_return(ret, as_user=None)
        assert len(doc["coverage_documents"]) == 1  # the live read
        # after the honest delete the same archive seam reads empty
        # (never a reconstruction)
        from apps.peppol.models import InvoiceNowCoverageDocument

        InvoiceNowCoverageDocument.objects.filter(
            gst_return=ret
        ).delete()
        doc2 = retention_service.archive_return(ret, as_user=None)
        assert doc2["coverage_documents"] == []


class TestTheExportBeforePurgeGuarantee:
    """Wave B — the structural form: no archive, no purge."""

    def _eligible(
        self, suffix: str
    ) -> tuple[Organisation, GSTReturn]:
        org = _make_org(suffix)
        ret = _make_return(org)
        _make_children(org, ret)
        return org, ret

    def test_b1_the_purge_without_the_archive_dir_refuses(
        self, test_user: Any
    ) -> None:
        import io

        from django.core.management import call_command
        from django.core.management.base import CommandError

        org, ret = self._eligible("B01")
        out = io.StringIO()
        with pytest.raises(CommandError) as excinfo:
            call_command(
                "retention_purge_admin",
                "--purge",
                "--return",
                str(ret.id),
                "--as-user",
                test_user.email,
                "--commit",
                stdout=out,
                stderr=out,
            )
        assert "export-before-purge" in str(excinfo.value)
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_b2_the_archive_lands_and_survives_the_purge(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        import io

        from django.core.management import call_command

        org, ret = self._eligible("B02")
        out = io.StringIO()
        call_command(
            "retention_purge_admin",
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
            stdout=out,
            stderr=out,
        )
        target = tmp_path / f"return_{ret.id}.json"
        assert target.exists()
        # the children are gone, the return is gone, the archive
        # REMAINS (the warm-storage tier)
        assert not GSTReturn.objects.filter(id=ret.id).exists()
        doc = json.loads(target.read_text(encoding="utf-8"))
        assert doc["kind"] == "retention_archive"
        assert doc["return"]["id"] == str(ret.id)
        assert len(doc["coverage_documents"]) == 1
        assert len(doc["settlement_allocations"]) == 1
        assert len(doc["retained_assets"]) == 1

    def test_b3_the_audit_row_carries_the_path_and_digest(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        import io

        from django.core.management import call_command

        from apps.core.models import AuditEventLog

        org, ret = self._eligible("B03")
        out = io.StringIO()
        call_command(
            "retention_purge_admin",
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
            stdout=out,
            stderr=out,
        )
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).order_by("-id").first()
        assert row is not None
        new_data = row.new_data
        assert new_data is not None
        assert new_data["archive_path"] == str(
            tmp_path / f"return_{ret.id}.json"
        )
        assert len(new_data["archive_sha256"]) == 64

    def test_b4_the_file_digest_round_trips(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The receiver re-derives: strip the two envelope keys,
        hash the canonical JSON — the audit row's digest."""
        import io

        from django.core.management import call_command

        from apps.core.models import AuditEventLog

        org, ret = self._eligible("B04")
        out = io.StringIO()
        call_command(
            "retention_purge_admin",
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
            stdout=out,
            stderr=out,
        )
        target = tmp_path / f"return_{ret.id}.json"
        doc = json.loads(target.read_text(encoding="utf-8"))
        basis = {
            key: value
            for key, value in doc.items()
            if key not in ("archived_at", "archived_by")
        }
        digest = hashlib.sha256(
            _canonical(basis).encode("utf-8")
        ).hexdigest()
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).order_by("-id").first()
        assert row is not None
        assert row.new_data is not None
        assert row.new_data["archive_sha256"] == digest

    def test_b5_the_nonexistent_dir_refuses(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        import io

        from django.core.management import call_command
        from django.core.management.base import CommandError

        org, ret = self._eligible("B05")
        bogus = tmp_path / "does" / "not" / "exist"
        out = io.StringIO()
        with pytest.raises(CommandError) as excinfo:
            call_command(
                "retention_purge_admin",
                "--purge",
                "--return",
                str(ret.id),
                "--archive-dir",
                str(bogus),
                "--as-user",
                test_user.email,
                "--commit",
                stdout=out,
                stderr=out,
            )
        assert "never creates trees" in str(excinfo.value)
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_b6_the_prior_archive_is_never_overwritten(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        import io

        from django.core.management import call_command
        from django.core.management.base import CommandError

        org, ret = self._eligible("B06")
        target = tmp_path / f"return_{ret.id}.json"
        target.write_text("{}", encoding="utf-8")
        out = io.StringIO()
        with pytest.raises(CommandError) as excinfo:
            call_command(
                "retention_purge_admin",
                "--purge",
                "--return",
                str(ret.id),
                "--archive-dir",
                str(tmp_path),
                "--as-user",
                test_user.email,
                "--commit",
                stdout=out,
                stderr=out,
            )
        assert "never overwritten" in str(excinfo.value)
        # the pre-existing file is untouched + the return survives
        assert target.read_text(encoding="utf-8") == "{}"
        assert GSTReturn.objects.filter(id=ret.id).exists()
