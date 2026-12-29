"""P325/Wave B — the residual-input-tax filing acknowledgment (r5's
L-3 row, validated at source: the P319/C zero-basis WARNING exists at
the serializer — a period with residual input tax and NO supplies
(rate None) names the operator's decision — but the FILING seam
neither blocks nor records an acknowledgment; the filer can file the
un-attributed residual state with the warning never surfacing in the
filing evidence).

The acknowledged lane this wave lands (docs/REMEDIATION_PLAN_
2026-12-29_P325.md §1 B — never a hard block, the statutory act
proceeds with the filer's attestation): ``file_return`` gains the
``residual_acknowledged`` tender; the zero-basis state without the
flag answers the typed ``residual_input_tax_unacknowledged``
refusal (the same remedy copy the warning carries — the longer-period
rate via the box override with workings, or the residual waits for a
period with supplies); WITH the flag the filing proceeds and the
declaration carries the attestation (who, when). Quiet when the
residual is zero or a real rate exists — the warning pair's own
quiet conditions mirrored exactly.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.core.models import (
    AppUser,
    GSTReturn,
    Organisation,
    Role,
    UserOrganisation,
)
from apps.gst.services.return_service import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _book(
    *,
    residual: Decimal,
    rate: int | None,
    email_domain: str = "p325.test",
) -> tuple[AppUser, Organisation, GSTReturn]:
    """A privileged owner + an org + a COMPUTED zero-basis return ready
    to file (the P151 _book idiom + the P319 zero-basis figures: an
    RC-only period — output tax 36.00, Box 7 = 0, residual 36.00,
    rate None)."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"filer@{email_domain}",
        full_name="P325 Filer",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
    )
    user.set_password("testpassword123")
    user.save()
    org = Organisation.objects.create(
        name=f"Residual Org {email_domain}",
        uen=f"UEN{uuid.uuid4().hex[:8]}",
        gst_registered=False,
    )
    role = Role.objects.create(
        org=org,
        name="Owner",
        can_manage_org=True,
        can_file_gst=True,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    gst_return = GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="COMPUTED",
        # the RC-only period's own figures (the P319 exhibit shape)
        box5_total_taxable_purchases=Decimal("400.00"),
        box6_output_tax=Decimal("36.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("36.00"),
        box14_reverse_charge_supplies=Decimal("400.00"),
        box18_net_gst_copy=Decimal("36.00"),
        box20_total_tax=Decimal("36.00"),
        residual_input_tax=residual,
        apportionment_rate=rate,
        apportioned_input_tax=Decimal("0"),
        computed_at=timezone.now(),
        legacy_fallback_rows=0,
    )
    return user, org, gst_return


class TestTheResidualAcknowledgmentP325:
    def test_b1_the_unacknowledged_zero_basis_filing_refuses(self) -> None:
        """B1: filing a return with residual input tax and NO
        attribution basis (rate None) WITHOUT the acknowledgment flag
        answers the typed refusal naming the state and the remedy —
        never a silent filing of the un-attributed residual."""
        user, org, gst_return = _book(residual=Decimal("36.00"), rate=None)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P325-B1",
            )
        detail = str(raised.value)
        assert "residual" in detail.lower() and "acknowledg" in detail.lower(), (
            f"the typed refusal must name the residual-acknowledgment state: {detail}"
        )
        assert getattr(raised.value, "code", None) == "residual_input_tax_unacknowledged", (
            "the typed code rides the refusal (the query surface the "
            "API guide documents)"
        )

    def test_b2_the_acknowledged_filing_carries_the_attestation(self) -> None:
        """B2: WITH the flag the filing proceeds (the statutory act
        with the filer's attestation) and the declaration records it —
        the residual_acknowledged attestation (who, when)."""
        user, org, gst_return = _book(
            residual=Decimal("36.00"), rate=None, email_domain="p325-b2.test"
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P325-B2",
            residual_acknowledged=True,
        )
        d = dict(filed.filing_declaration or {})
        assert d.get("residual_acknowledged") is True, (
            "the declaration carries the filer's attestation (the L-3 "
            "acknowledgment record — who decided, on record)"
        )
        assert d.get("residual_acknowledged_by") == str(user.id)
        assert d.get("residual_acknowledged_at") is not None

    def test_b3_the_zero_residual_filing_is_quiet(self) -> None:
        """B3: the quiet control — residual 0 (the warning pair's own
        quiet condition) files WITHOUT the flag; no refusal, no
        attestation on the declaration."""
        user, org, gst_return = _book(
            residual=Decimal("0"), rate=None, email_domain="p325-b3.test"
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P325-B3",
        )
        d = dict(filed.filing_declaration or {})
        assert "residual_acknowledged" not in d, (
            "the zero-residual filing carries no acknowledgment (the "
            "gate's own quiet condition — nothing to attest)"
        )

    def test_b4_the_real_rate_filing_is_quiet(self) -> None:
        """B4: the other quiet control — a REAL apportionment rate
        exists (the attribution basis exists; only the no-basis state
        gates) files without the flag."""
        user, org, gst_return = _book(
            residual=Decimal("36.00"), rate=61, email_domain="p325-b4.test"
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P325-B4",
        )
        d = dict(filed.filing_declaration or {})
        assert "residual_acknowledged" not in d, (
            "the real-rate filing carries no acknowledgment (the basis "
            "exists — the gate never fires)"
        )

    def test_b5_the_api_serializer_surfaces_the_flag(self) -> None:
        """B5: the API lane — the file endpoint's request body carries
        the optional ``residual_acknowledged`` boolean (the operator's
        attestation tender); the serializer declares it so the flag
        reaches the service seam."""
        from apps.gst.serializers import GSTReturnFileSerializer

        serializer = GSTReturnFileSerializer(
            data={
                "filing_reference": "MYTAX-P325-B5",
                "residual_acknowledged": True,
            }
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data.get("residual_acknowledged") is True
