"""P251 — the UEN VERIFIED gate on the Peppol pre-dispatch (the plan's
§2.1; docs/REMEDIATION_PLAN_2026-12-18_P251.md). The P243 ADR-4
transmission half, never landed: the filing seam got the
``require_verified_uen_filing`` knob (the typed
``uen_claim_unverified`` refusal in ``file_return``), but the
InvoiceNow transmission path still checks only
``org.uen`` existence — an org whose UEN claim is PENDING (or
effectively EXPIRED) can transmit statutory documents while the
knob is ON.

The five 2026-12-18 reports' M06/M07 family named exactly this:
"UEN verification is not a statutory-use gate" — the claim registry
exists (P240), the knob exists (P243), the gate must cover EVERY
statutory egress surface, the transmission included.

The design (ADR-P251-1 — the file gate's own idiom, the P208
four-eyes precedent): when the knob is ON and the org's claim
posture reads PENDING or EXPIRED, ``transmit_invoice`` refuses with
the SAME typed code ``uen_claim_unverified`` BEFORE the
transmission-log row is created and before any XML generation or
adapter call. VERIFIED and LEGACY (the pre-rung bridge, the
grandfather doctrine) proceed; knob OFF (the default) keeps the
demo/sandbox posture.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import Organisation, UENClaim
from apps.peppol.models import (
    OrganisationPeppolSettings,
    PeppolTransmissionLog,
)
from apps.peppol.services.transmission_service import TransmissionService
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

VERIFIED_UEN_KEY = "require_verified_uen_filing"


def _configure_peppol(org: Organisation) -> OrganisationPeppolSettings:
    """A fully-configured OrganisationPeppolSettings row (the wiring
    module's own shape, reproduced typed — the P235 ratchet's
    no-untyped-call discipline)."""
    return OrganisationPeppolSettings.objects.create(
        org=org,
        access_point_provider="storecove",
        access_point_api_url="https://api.storecove.com",
        access_point_api_key="test-key",
        access_point_client_id="test-client",
        auto_transmit=False,
        is_active=True,
        access_point_legal_entity_id="1234567890",  # P243: the legalEntityId
    )


def _peppol_ready_invoice(
    org: Organisation, status: str = "APPROVED"
) -> Any:
    """An APPROVED document with a Peppol-registered recipient (the
    wiring module's own shape, typed)."""
    contact = create_test_contact(
        org, peppol_id="0195:SG-UUID:demo-recipient"
    )
    return create_test_invoice(org, contact, status=status)


def _pending_claim(org: Any) -> UENClaim:
    """A live PENDING claim on the org (the P243 create seam's shape)."""
    return UENClaim.objects.create(
        org=org,
        uen=org.uen or "202612345X",
        entity_name="P251 Reservation Co",
        status="PENDING",
        claimed_by=None,
        expires_at=dj_tz.now() + timedelta(days=14),
    )


def _verified_claim(org: Any) -> UENClaim:
    claim = _pending_claim(org)
    claim.status = "VERIFIED"
    claim.evidence_reference = "ACRA search 2026-12-18"
    claim.verified_at = dj_tz.now()
    claim.save(update_fields=["status", "evidence_reference", "verified_at"])
    return claim


def _set_knob(org: Any, *, enabled: bool) -> Any:
    from apps.core.services import org_policy_service

    return org_policy_service.set_policy(
        org, VERIFIED_UEN_KEY, {"enabled": enabled}
    )


def _assert_unverified_refusal(exc_info: Any, org: Any) -> None:
    """The typed contract: the P243 file gate's own code + the honest
    remedy copy (verify the claim or turn the knob off)."""
    assert exc_info.value.code == "uen_claim_unverified"
    assert "verify the claim" in exc_info.value.message.lower(), (
        exc_info.value.message
    )
    # BEFORE the log row: the refused attempt leaves no transmission
    # evidence (the statutory egress never started).
    assert PeppolTransmissionLog.objects.filter(org_id=org.id).count() == 0


class TestUenGateOnTransmission:
    """b1-b5 — the P243 ADR-4 transmission half, landed."""

    def test_b1_knob_on_pending_claim_refuses_before_log(
        self, test_organisation: Any
    ) -> None:
        _configure_peppol(test_organisation)
        invoice = _peppol_ready_invoice(test_organisation)
        _set_knob(test_organisation, enabled=True)
        _pending_claim(test_organisation)

        with pytest.raises(Exception) as exc_info:
            TransmissionService().transmit_invoice(
                str(invoice.id), str(test_organisation.id)
            )
        _assert_unverified_refusal(exc_info, test_organisation)

    def test_b2_knob_on_verified_claim_transmits(
        self, test_organisation: Any
    ) -> None:
        _configure_peppol(test_organisation)
        invoice = _peppol_ready_invoice(test_organisation)
        _set_knob(test_organisation, enabled=True)
        _verified_claim(test_organisation)

        # The gate is the claim state, not a blanket block: the
        # transmission proceeds (the mock-adapter contract the wiring
        # module proves — a log row is created and reaches a terminal
        # state).
        log = TransmissionService().transmit_invoice(
            str(invoice.id), str(test_organisation.id)
        )
        assert log is not None
        assert PeppolTransmissionLog.objects.filter(
            org_id=test_organisation.id
        ).count() >= 1

    def test_b3_knob_off_keeps_p243_posture(self, test_organisation: Any) -> None:
        """The knob OFF (the default) — the demo/sandbox posture
        stands: a PENDING claim does not block the transmission."""
        _configure_peppol(test_organisation)
        invoice = _peppol_ready_invoice(test_organisation)
        _pending_claim(test_organisation)

        log = TransmissionService().transmit_invoice(
            str(invoice.id), str(test_organisation.id)
        )
        assert log is not None

    def test_b4_legacy_posture_transmits(self, test_organisation: Any) -> None:
        """The grandfather doctrine: LEGACY (the pre-rung holding,
        disclosed, never a refusal) proceeds even with the knob ON."""
        _configure_peppol(test_organisation)
        invoice = _peppol_ready_invoice(test_organisation)
        _set_knob(test_organisation, enabled=True)
        # No claim row at all + a pre-rung org.uen holding → the
        # position reads LEGACY (the uen_claim_service bridge).

        log = TransmissionService().transmit_invoice(
            str(invoice.id), str(test_organisation.id)
        )
        assert log is not None

    def test_b5_refusal_names_the_remedy(
        self, test_organisation: Any
    ) -> None:
        """The typed refusal's copy names the knob (the honest remedy:
        verify the UEN or turn the policy off) — the file gate's own
        text shape."""
        _configure_peppol(test_organisation)
        invoice = _peppol_ready_invoice(test_organisation)
        _set_knob(test_organisation, enabled=True)
        _pending_claim(test_organisation)

        with pytest.raises(Exception) as exc_info:
            TransmissionService().transmit_invoice(
                str(invoice.id), str(test_organisation.id)
            )
        err = exc_info.value
        message = str(getattr(err, "message", "") or err)
        assert "require_verified_uen_filing" in message, message
        assert "PENDING" in message, message
