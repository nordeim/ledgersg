"""P272 — the coverage declaration write seam's evidence honesty (the
null-coercion arm of the write family, beside the web form's fabrication
arm in the dialog module's own rows).

**The finding (validated at source this session, with a live scratch
reproduction — a pytest module run at ``5006879b``, captured — all six
arms green — then deleted):** ``declare_document``'s ``_bounded`` family
runs ``str(payload.get(field, ...))`` — a JSON ``null`` VALUE becomes
the LITERAL STRING ``"None"``, which is truthy:

- ``evidence_ref: null`` stored the string ``"None"`` — ``_row_status``
  read SUBMITTED (fabricated statutory evidence; the P263 doctrine's
  own vocabulary bypassed);
- ``exclusion_reason: null`` stored ``"None"`` — a STANDARD_RATED
  purchase read EXCLUDED (a fabricated exclusion), and the P264/A06
  invariant "an exclusion without a reason never lands" was bypassed on
  the OUT_OF_SCOPE arm (the truthy string satisfied the non-empty
  check);
- ``document_ref: null`` keyed a row on the ref ``"None"``;
- ``counterparty_name: null`` / ``counterparty_uen: null`` stored the
  string ``"None"`` in the counterparty columns.

The pattern family audited across the codebase: the OTHER
``str(payload.get(...))`` sites (direction/type/date/channel/supply_type
in this service) all land in typed 400 refusals (defensible contracts)
and ``webauthn_service.py:777`` uses ``or ""`` (null-safe) — the damage
was exactly ``_bounded``'s five fields.

The fix (the write-seam validation slice, the same family pattern
P256/P264 used for the typed-parsing close): a JSON ``null`` takes the
ABSENT key's semantics — ``_bounded`` returns ``None`` for it, never
``str(None)``. NO schema rung, NO build change, NO change to
``_row_status``, the typed refusals, or the P256/P264 validation
family; the read family (P268–P271) is untouched.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

import pytest
from django.utils import timezone

from apps.core.models import Contact, GSTReturn
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import (
    CoverageError,
    coverage_position,
    declare_document,
)
from tests.peppol.test_coverage_stale_read_p270 import _make_return

pytestmark = pytest.mark.django_db


@pytest.fixture
def contact(test_organisation: Any) -> Contact:
    return Contact.objects.create(
        org=test_organisation,
        contact_type="SUPPLIER",
        name="P272 Supplier Pte Ltd",
        uen="202677779B",
    )


@pytest.fixture
def q1(test_organisation: Any) -> GSTReturn:
    return _make_return(test_organisation, date(2026, 1, 1), date(2026, 3, 31))


def _payload(form_ref: str | None, **overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "direction": "INWARD",
        "channel": "NON_PEPPOL",
        "document_type": "INVOICE",
        "document_ref": form_ref,
        "document_date": date(2026, 2, 10).isoformat(),
        "counterparty_name": "P272 Supplier Pte Ltd",
        "supply_type": "STANDARD_RATED",
        "net_amount": "100",
        "gst_amount": "7",
    }
    base.update(overrides)
    return base


_NOW = datetime(2026, 2, 15, 9, 0, 0)


class TestDeclareNullHonestyP272:
    """Wave A1 — a JSON null takes the absent key's semantics in every
    ``_bounded`` field (the fabrication class closes at the write
    seam)."""

    def test_a_null_evidence_ref_stores_null_and_reads_declared(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The scratch reproduction's B1 arm, now the gate: a JSON null
        evidence_ref stores NULL (never the literal string "None") and
        the row reads DECLARED — the P263 operator-assertion doctrine
        the P271 totals/badges/chips were built for."""
        row = declare_document(
            org=test_organisation,
            gst_return=q1,
            payload=_payload(
                "SUP-BILL-272-01",
                evidence_ref=None,
                submitted_at=timezone.make_aware(_NOW).isoformat(),
            ),
        )
        stored = InvoiceNowCoverageDocument.objects.get(pk=row.pk)
        assert stored.evidence_ref is None  # never the string "None"
        position = coverage_position(test_organisation, q1)
        assert position["rows"][0]["submission_status"] == "DECLARED"
        assert position["totals"]["declared"] == 1
        assert position["totals"]["submitted"] == 0

    def test_a_null_exclusion_reason_never_fabricates_an_exclusion(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The B2 arm: a null exclusion_reason on a STANDARD_RATED
        declaration stores NULL and the row reads per its own
        vocabulary (the DECLARED doctrine) — never EXCLUDED over the
        fabricated string "None"."""
        row = declare_document(
            org=test_organisation,
            gst_return=q1,
            payload=_payload(
                "SUP-BILL-272-02",
                exclusion_reason=None,
                submitted_at=timezone.make_aware(_NOW).isoformat(),
            ),
        )
        stored = InvoiceNowCoverageDocument.objects.get(pk=row.pk)
        assert stored.exclusion_reason is None
        position = coverage_position(test_organisation, q1)
        assert position["rows"][0]["submission_status"] == "DECLARED"
        assert position["totals"]["excluded"] == 0

    def test_the_out_of_scope_reason_invariant_holds_over_a_null(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The B2b arm: the P264/A06 invariant — an OUT_OF_SCOPE
        declaration REQUIRES a non-empty reason. A null reason is an
        ABSENT reason: the typed refusal fires (the pre-P272 coercion
        landed the row with the fabricated string "None")."""
        with pytest.raises(CoverageError) as raised:
            declare_document(
                org=test_organisation,
                gst_return=q1,
                payload=_payload(
                    "SUP-BILL-272-03",
                    supply_type="OUT_OF_SCOPE",
                    net_amount="100",
                    gst_amount="0",
                    exclusion_reason=None,
                ),
            )
        assert raised.value.code == "coverage_exclusion_reason_required"

    def test_a_null_document_ref_is_the_absent_ref(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The B3 arm: a null document_ref answers the typed
        required-ref refusal — never a row keyed on the ref "None"."""
        with pytest.raises(CoverageError) as raised:
            declare_document(
                org=test_organisation,
                gst_return=q1,
                payload=_payload(None),
            )
        assert raised.value.code == "coverage_document_ref_required"

    def test_a_null_counterparty_takes_the_honest_fallbacks(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The B4 arm: a null counterparty_name takes the honest
        "Unknown counterparty" fallback and a null counterparty_uen
        stores NULL — never the string "None" in either column."""
        row = declare_document(
            org=test_organisation,
            gst_return=q1,
            payload=_payload(
                "SUP-BILL-272-04",
                counterparty_name=None,
                counterparty_uen=None,
                submitted_at=timezone.make_aware(_NOW).isoformat(),
            ),
        )
        stored = InvoiceNowCoverageDocument.objects.get(pk=row.pk)
        assert stored.counterparty_name == "Unknown counterparty"
        assert stored.counterparty_uen is None

    def test_the_absent_key_and_the_null_take_the_same_semantics(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The control: the key entirely absent (the P256/P264
        behavior) and the explicit JSON null now take the SAME
        semantics — both declarations land identically (the
        equivalence the fix exists for)."""
        row_null = declare_document(
            org=test_organisation,
            gst_return=q1,
            payload=_payload(
                "SUP-BILL-272-05",
                evidence_ref=None,
                submitted_at=timezone.make_aware(_NOW).isoformat(),
            ),
        )
        row_absent = declare_document(
            org=test_organisation,
            gst_return=q1,
            payload=_payload(
                "SUP-BILL-272-06",
                submitted_at=timezone.make_aware(_NOW).isoformat(),
            ),
        )
        assert row_null.evidence_ref is None
        assert row_absent.evidence_ref is None
        position = coverage_position(test_organisation, q1)
        assert position["totals"]["declared"] == 2

    def test_a_real_evidence_reference_still_reads_submitted(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The control: a REAL IRAS reference string still stores and
        reads SUBMITTED (the statutory path unchanged — the fix only
        widens the honest null/absent semantics)."""
        row = declare_document(
            org=test_organisation,
            gst_return=q1,
            payload=_payload(
                "SUP-BILL-272-07",
                evidence_ref="IRAS-SUB-272-001",
                submitted_at=timezone.make_aware(_NOW).isoformat(),
            ),
        )
        stored = InvoiceNowCoverageDocument.objects.get(pk=row.pk)
        assert stored.evidence_ref == "IRAS-SUB-272-001"
        position = coverage_position(test_organisation, q1)
        assert position["rows"][0]["submission_status"] == "SUBMITTED"
        assert position["totals"]["submitted"] == 1
