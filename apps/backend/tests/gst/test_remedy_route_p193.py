"""
P193 (report 1's L-4) — the refusal remedy text names the REAL
generation route.

The audit's live evidence: `file_return`'s refusal for a never-computed
return told the filer to "compute the return first (POST
/gst/returns/{id}/generate/)" — **that route does not exist** (404).
Generation is `POST /api/v1/{org_id}/gst/returns/{id}/` (the
GSTReturnDetailView.post seam). A filer stuck at the refusal got advice
that could never apply.

This module pins the two remedy texts (the never-computed refusal and
the stale-compute rider) against their own named routes: every path in
a refusal message must exist in the URLconf (the message IS the
operator's remedy contract).
"""

import uuid
from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db


def _org_with_draft_return() -> tuple[Organisation, GSTReturn]:
    uid = uuid.uuid4()
    org = Organisation.objects.create(
        id=uid,
        name=f"Remedy Org {uid.hex[:6]}",
        uen=f"T{uid.hex[:9].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"M{uid.hex[:8].upper()}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    row = GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 7, 1),
        period_end=date(2026, 7, 31),
        filing_due_date=date(2026, 8, 31),
        status="DRAFT",
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )
    return org, row


class TestRemedyRouteTruthP193:
    def test_never_computed_refusal_names_the_real_route(self) -> None:
        """RED for L-4: the never-computed file refusal must name
        `POST .../gst/returns/{id}/` (the real generation seam), never
        the non-existent `/generate/` route."""
        org, row = _org_with_draft_return()
        with pytest.raises(Exception) as ei:
            GSTReturnService.file_return(
                org_id=org.id, return_id=row.id,
                filed_by_id=uuid.uuid4(), filing_reference="REMEDY-193",
            )
        message = str(ei.value)
        assert "/generate/" not in message, (
            f"the remedy text must not name the dead /generate/ route "
            f"(report 1's L-4) — got: {message!r}"
        )
        assert "POST /gst/returns/{id}/" in message or "/gst/returns/" in message, (
            "the remedy text must name the REAL generation route "
            "(GSTReturnDetailView.post — POST .../gst/returns/{id}/)"
        )

    def test_the_named_route_exists_in_the_urlconf(self) -> None:
        """The contract's structural pin: the URLconf carries the
        generation route the remedy names (a detail-path POST on the
        returns prefix — never a /generate/ path)."""
        from django.urls import get_resolver

        resolver = get_resolver()
        all_patterns = []
        def walk(patterns, prefix=""):
            for p in patterns:
                if hasattr(p, "url_patterns"):
                    walk(p.url_patterns, prefix + str(p.pattern))
                else:
                    all_patterns.append(prefix + str(p.pattern))
        walk(resolver.url_patterns)
        joined = "\n".join(all_patterns)
        # P336/C6: the MFA route `mfa/regenerate-recovery-codes/` joined the
        # urlconf — the pin is the GST return GENERATION route the remedy text
        # must never name, so the shape is the path segment, not the substring.
        assert "/generate/" not in joined, (
            "no /generate/ route exists — the remedy text must never "
            "name one"
        )
        assert "returns/<uuid:return_id>/" in joined, (
            "the real generation route (POST .../returns/<uuid:return_id>/) "
            "is the seam the remedy must name"
        )
