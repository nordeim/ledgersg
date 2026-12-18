"""P97 — the AP egress seam: the URL allow-list + the key envelope (audits
A15 + report-2's H-02).

The 2026-12-05 audit's A15 (Reasoned): the org-scoped
``OrganisationPeppolSettings`` row carries the Access-Point API key in
PLAINTEXT (the schema's own comment: "should be encrypted at
application level") and the endpoint URL is unconstrained — whatever is
stored is handed to the HTTP client at transmission time.

The fix (T2): the key is SEALED at write (a Fernet envelope,
``enc:``-prefixed, the legacy plaintext passthrough) and UNSEALED at
the egress moment; the URL's host must be on the settings-driven
``AP_URL_ALLOWLIST`` when the adapter is constructed (fail closed).
"""

import pytest

from apps.peppol.models import OrganisationPeppolSettings
from apps.peppol.services.transmission_service import TransmissionService
from common.ap_crypto import seal, unseal
from common.exceptions import ValidationError


def _peppol_row(org, **kw):

    defaults = {
        "access_point_provider": "Storecove",
        "access_point_api_key": "sk-live-test-1234567890",
        # P243/P244: the Storecove legalEntityId joins is_configured
        # (the adapter construction's own contract)
        "access_point_legal_entity_id": "1234567890",
        "access_point_client_id": "client-1",
        "access_point_api_url": "https://api.storecove.com",
        "auto_transmit": False,
        "transmission_retry_attempts": 3,
    }
    defaults.update(kw)
    row, _ = OrganisationPeppolSettings.objects.update_or_create(org=org, defaults=defaults)
    return row


class TestTheKeyEnvelope:
    @pytest.mark.django_db
    def test_a_written_key_is_stored_sealed(self, test_organisation) -> None:
        row = _peppol_row(test_organisation)
        row.refresh_from_db()
        assert row.access_point_api_key.startswith("enc:"), (
            "the AP key must be stored as a sealed envelope (enc:…), never "
            f"plaintext — got {row.access_point_api_key[:12]}…"
        )
        assert "sk-live-test-1234567890" not in row.access_point_api_key
        assert unseal(row.access_point_api_key) == "sk-live-test-1234567890"

    @pytest.mark.django_db
    def test_a_legacy_plaintext_row_still_transmits(self, test_organisation) -> None:
        """A pre-envelope row (written past the ORM seal) keeps working —
        unseal passes non-enc: values through unchanged."""
        row = _peppol_row(test_organisation)
        OrganisationPeppolSettings.objects.filter(id=row.id).update(
            access_point_api_key="legacy-plaintext-key"
        )
        assert (
            unseal(OrganisationPeppolSettings.objects.get(id=row.id).access_point_api_key)
            == "legacy-plaintext-key"
        )

    def test_unseal_fails_closed_on_a_wrong_key(self) -> None:
        sealed = seal("sk-live-secret")
        # a DIFFERENT key (rotation without re-sealing) must fail closed,
        # never hand back garbage
        from cryptography.fernet import Fernet
        from django.test import override_settings

        other = Fernet.generate_key().decode()
        with override_settings(AP_ENCRYPTION_KEY=other), pytest.raises(ValidationError):
            unseal(sealed)

    def test_seal_requires_an_encryption_key(self) -> None:
        from django.test import override_settings

        with override_settings(AP_ENCRYPTION_KEY=""), pytest.raises(ValidationError):
            seal("sk-live-secret")


class TestTheEgressAllowList:
    @pytest.mark.django_db
    def test_the_adapter_receives_the_unsealed_key(self, test_organisation) -> None:
        row = _peppol_row(test_organisation)
        service = TransmissionService()
        adapter = service.get_adapter_for_org(test_organisation.id, row)
        assert adapter.api_key == "sk-live-test-1234567890", (
            "the adapter must receive the UNSEALED key at the egress moment"
        )

    @pytest.mark.django_db
    def test_a_non_allowlisted_url_is_refused_at_egress(self, test_organisation) -> None:
        row = _peppol_row(test_organisation, access_point_api_url="https://evil.example.com")
        service = TransmissionService()
        with pytest.raises(Exception, match="(?i)allow"):
            service.get_adapter_for_org(test_organisation.id, row)

    @pytest.mark.django_db
    def test_the_documented_hosts_are_allowed(self, test_organisation) -> None:
        """The two documented hosts construct cleanly (the allow-list's
        own contract)."""
        service = TransmissionService()
        for host in ("https://api.storecove.com", "https://api-sandbox.storecove.com"):
            row = _peppol_row(test_organisation, access_point_api_url=host)
            adapter = service.get_adapter_for_org(test_organisation.id, row)
            assert adapter is not None


class TestTheKeyNeverLeaks:
    @pytest.mark.django_db
    def test_the_settings_response_never_carries_the_key(self, test_organisation, auth_client):
        _peppol_row(test_organisation)
        response = auth_client.get(
            f"/api/v1/{test_organisation.id}/peppol/settings/", format="json"
        )
        body = str(response.data)
        assert "sk-live-test-1234567890" not in body, (
            "the API must never return the AP key (plaintext or sealed)"
        )
