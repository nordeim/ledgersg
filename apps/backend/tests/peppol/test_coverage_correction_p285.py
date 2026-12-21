"""P285 Waves B4 + B5 — the correction race and the ACTIVE filter
(reports 4 F-M03/F-M04, 6 M03/M04;
``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1).

B4 (the race): ``supersede_declaration`` read the original OUTSIDE
``transaction.atomic()`` with no ``select_for_update`` — two
concurrent corrections of the same declaration both read ACTIVE, both
attempted the terminal flip, and the loser surfaced the guard
trigger's RAISE as an HTTP 500 instead of the typed one-shot refusal.
The fix (the P231 locked-read doctrine): the read moves INSIDE the
atomic block under ``select_for_update``, the status re-checks after
the lock, and the correction's audit row lands ``critical=True`` (a
correction that cannot be audited does not happen — the P279
doctrine, now at the critical tier).

B5 (the ACTIVE filter): ``submit_manual_evidence`` selected its row
with an unordered ``.first()`` across the SUPERSEDED chain (a
correction's evidence could land on the dead original), and
``count_unmaterialised_source_documents`` counted declarations of
every status (a superseded declaration satisfied a source document).
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from datetime import timezone as dt_timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover — the annotation-only imports
    from apps.core.models import GSTReturn, Organisation

import pytest

import apps.peppol.services.coverage_service as coverage_module
from apps.peppol.services.coverage_service import (
    count_unmaterialised_source_documents,
    declare_document,
    submit_manual_evidence,
    supersede_declaration,
)
from tests.peppol.test_coverage_stale_read_p270 import _make_return

pytestmark = pytest.mark.django_db

SGT = dt_timezone(timedelta(hours=8))

COVERAGE_SERVICE = Path(coverage_module.__file__)


def _declare(
    org: Any,
    ret: GSTReturn,
    user: Any,
    ref: str,
    **overrides: Any,
) -> Any:
    payload: dict[str, Any] = {
        "direction": "INWARD",
        "document_ref": ref,
        "document_type": "INVOICE",
        "document_date": ret.period_start.isoformat(),
        "supply_type": "STANDARD_RATED",
        "net_amount": "80.00",
        "gst_amount": "7.20",
    }
    payload.update(overrides)
    return declare_document(
        org=org, gst_return=ret, payload=payload, user=user
    )


class TestTheCorrectionRaceP285:
    def test_b4a_the_original_reads_under_the_lock_inside_the_atomic(
        self,
    ) -> None:
        """The locked-read contract (the P231 source-assertion
        convention): the original's read must sit INSIDE the atomic
        block under ``select_for_update`` — the pre-fix shape read
        it before the transaction opened, so a concurrent correction
        could pass the ACTIVE check on a row its competitor had
        already flipped (the guard trigger's RAISE surfaced as a 500,
        never the typed refusal)."""
        source = COVERAGE_SERVICE.read_text(encoding="utf-8")
        body = source.split("def supersede_declaration", 1)[1]
        body = body.split("\ndef ", 1)[0]
        assert "select_for_update" in body, (
            "P285 B4a RED: supersede_declaration never locks the "
            "original row — the concurrent double-correction races "
            "(reports 4 F-M03 / 6 M03)"
        )
        # the lock's read must FOLLOW the atomic entry (the read
        # before the transaction is the pre-fix shape)
        atomic_at = body.find("with transaction.atomic():")
        lock_at = body.find("select_for_update")
        assert atomic_at != -1 and lock_at > atomic_at, (
            "the locked read must sit inside the atomic block"
        )

    def test_b4b_the_correction_audit_row_is_critical(self) -> None:
        """A correction that cannot be audited does not happen — the
        emission must carry ``critical=True`` (the P279 doctrine at
        the critical tier; the P132 source-assertion convention)."""
        source = COVERAGE_SERVICE.read_text(encoding="utf-8")
        body = source.split("def supersede_declaration", 1)[1]
        body = body.split("\ndef ", 1)[0]
        assert "critical=True" in body, (
            "P285 B4b RED: the correction's audit row is not "
            "critical — a failed emission must roll the correction "
            "back (the audits' exact ask)"
        )

    def test_b4c_the_second_correction_refuses_typed(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The behavioral arm: after one correction lands, a second
        correction of the SAME original refuses with the typed
        one-shot error (never the trigger's 500)."""
        ret = _make_return(
            test_organisation, date(2026, 1, 1), date(2026, 1, 31)
        )
        original = _declare(
            test_organisation, ret, test_user, "SUP-RACE-285"
        )
        supersede_declaration(
            org=test_organisation,
            declaration_id=original.id,
            payload={
                "direction": "INWARD",
                "document_ref": "SUP-RACE-285",
                "document_type": "INVOICE",
                "document_date": ret.period_start.isoformat(),
                "supply_type": "STANDARD_RATED",
                "net_amount": "90.00",
                "gst_amount": "8.10",
                "supersession_reason": "P285 b4c first correction",
            },
            user=test_user,
        )
        from apps.peppol.services.coverage_service import CoverageError

        with pytest.raises(CoverageError) as raised:
            supersede_declaration(
                org=test_organisation,
                declaration_id=original.id,
                payload={
                    "direction": "INWARD",
                    "document_ref": "SUP-RACE-285",
                    "document_type": "INVOICE",
                    "document_date": ret.period_start.isoformat(),
                    "supply_type": "STANDARD_RATED",
                    "net_amount": "95.00",
                    "gst_amount": "8.55",
                    "supersession_reason": "P285 b4c second correction",
                },
                user=test_user,
            )
        assert raised.value.code in {
            "coverage_already_superseded",
            "coverage_declaration_not_found",
        }, (
            f"the second correction must refuse typed (got "
            f"{raised.value.code})"
        )


class TestTheActiveFilterP285:
    def test_b5a_evidence_lands_on_the_live_head_never_the_superseded(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The audits' exact scenario: a corrected declaration chain
        (original SUPERSEDED, successor ACTIVE) — the evidence
        upgrade must find the LIVE head, never the dead original."""
        ret = _make_return(
            test_organisation, date(2026, 1, 1), date(2026, 1, 31)
        )
        original = _declare(
            test_organisation, ret, test_user, "SUP-CHAIN-285"
        )
        successor = supersede_declaration(
            org=test_organisation,
            declaration_id=original.id,
            payload={
                "direction": "INWARD",
                "document_ref": "SUP-CHAIN-285",
                "document_type": "INVOICE",
                "document_date": ret.period_start.isoformat(),
                "supply_type": "STANDARD_RATED",
                "net_amount": "85.00",
                "gst_amount": "7.65",
                "supersession_reason": "P285 b5a correction",
            },
            user=test_user,
        )
        row = submit_manual_evidence(
            org=test_organisation,
            gst_return=ret,
            direction="INWARD",
            document_type="INVOICE",
            document_ref="SUP-CHAIN-285",
            evidence_ref="IRAS-CHAIN-285",
            submitted_at=datetime(2026, 2, 10, 9, 0, tzinfo=SGT),
            user=test_user,
        )
        assert row.id == successor.id, (
            "P285 B5a RED: the evidence landed on the superseded "
            "original (the unordered .first() across the chain) — "
            "the live head must carry it"
        )
        original.refresh_from_db()
        successor.refresh_from_db()
        assert original.evidence_ref is None
        assert successor.evidence_ref == "IRAS-CHAIN-285"

    def test_b5b_a_superseded_declaration_never_satisfies_a_source(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The read arm: ``count_unmaterialised_source_documents``
        counts only ACTIVE declarations. The constructible exhibit is
        the RE-POINTED correction chain: the operator declared the
        evidence against the wrong document (identity 001), then the
        correction re-pointed the chain at the right one (identity
        002) — the mis-pointed identity is left with ONLY a dead
        SUPERSEDED row. The pre-fix read counted the dead row, so the
        mis-pointed source read covered (the false-clean); the honest
        read reports it missing again (the correction moved the only
        live declaration to the other identity)."""
        from apps.core.models import Contact, InvoiceDocument

        ret = _make_return(
            test_organisation, date(2026, 1, 1), date(2026, 1, 31)
        )
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P285 B5b Supplier",
            uen=f"2026B5B{(test_organisation.uen or '')[-4:]}",
        )
        # TWO source documents in the period — the pair the re-pointed
        # correction straddles (both carry the covered status + the
        # purchase type, so BOTH hold a membership in the count)
        for number in ("B5B-SUP-001", "B5B-SUP-002"):
            InvoiceDocument.objects.create(
                org=test_organisation,
                document_type="PURCHASE_INVOICE",
                document_number=number,
                contact=contact,
                issue_date=date(2026, 1, 10),
                due_date=date(2026, 1, 31),
                currency="SGD",
                exchange_rate="1.000000",
                supply_class="STANDARD",
                total_excl="80.0000",
                gst_total="7.2000",
                total_incl="87.2000",
                amount_paid="0",
                status="SENT",
            )
        # the declaration was made against the WRONG document (identity
        # 001); the correction RE-POINTS the chain at identity 002 — the
        # original keeps identity 001 and dies (SUPERSEDED-only, never
        # ACTIVE again), the successor carries identity 002 alive
        original = _declare(
            test_organisation,
            ret,
            test_user,
            "B5B-SUP-001",
        )
        successor = supersede_declaration(
            org=test_organisation,
            declaration_id=original.id,
            payload={
                "direction": "INWARD",
                "document_ref": "B5B-SUP-002",
                "document_type": "INVOICE",
                "document_date": ret.period_start.isoformat(),
                "supply_type": "STANDARD_RATED",
                "net_amount": "80.00",
                "gst_amount": "7.20",
                "supersession_reason": "P285 b5b re-pointed correction",
            },
            user=test_user,
        )
        assert successor.declaration_status == "ACTIVE"
        original.refresh_from_db()
        assert original.declaration_status == "SUPERSEDED"
        missing = count_unmaterialised_source_documents(
            test_organisation, ret
        )
        assert missing == 1, (
            f"P285 B5b RED: the dead identity-001 row still satisfies "
            f"the mis-pointed source (got {missing} missing — a "
            "superseded declaration shadowed the source document)"
        )
