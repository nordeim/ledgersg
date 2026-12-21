"""P285 Wave B1 — the settings round-trip (reports 4 F-H03, 5 M-03,
6 H07; ``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1).

The audits' live-verified find: ``PeppolSettingsView.get`` never
returns ``access_point_url`` / ``access_point_legal_entity_id``, but
the settings card prefills both from GET and PATCHes both
unconditionally — after configuring the AP, ANY unrelated save
(reload, change ``auto_transmit``, save) sends the empty-string
fallbacks and silently wipes the stored credentials, flipping
``is_configured`` false. The fix: GET returns both non-secret fields
(``None`` when absent — the write-only pair, the API key, never
renders).
"""

from __future__ import annotations

from typing import Any

import pytest

pytestmark = pytest.mark.django_db


class TestSettingsRoundTripP285:
    def _patch(self, client: Any, org_id: Any, payload: dict[str, Any]) -> Any:
        return client.patch(
            f"/api/v1/{org_id}/peppol/settings/",
            data=payload,
            format="json",
        )

    def _get(self, client: Any, org_id: Any) -> Any:
        return client.get(f"/api/v1/{org_id}/peppol/settings/")

    def test_b1a_get_returns_the_ap_pair(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        """The RED lane: GET must carry both non-secret AP fields —
        the card's prefill basis (the audits' exact probe)."""
        resp = self._get(auth_client, test_organisation.id)
        assert resp.status_code == 200, resp.content[:400]
        body = resp.json()
        assert "access_point_url" in body, (
            "P285 B1a RED: GET omits access_point_url — the settings "
            "card prefills '' and the next save wipes the stored URL "
            "(reports 4 F-H03 / 5 M-03 / 6 H07)"
        )
        assert "access_point_legal_entity_id" in body, (
            "P285 B1a RED: GET omits access_point_legal_entity_id — "
            "the same wipe on the LEI"
        )

    def test_b1b_the_roundtrip_survives_an_unrelated_save(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        """The acceptance shape: configure the AP, then perform the
        audits' journey — a GET (the card's prefill), an unrelated
        PATCH (auto_transmit only, the empty-string fallbacks riding
        along), then read the model. The stored URL and LEI must
        survive."""
        resp = self._patch(
            auth_client,
            test_organisation.id,
            {
                "access_point_url": "https://api.storecove.com",
                "access_point_legal_entity_id": "123456",
            },
        )
        assert resp.status_code == 200, resp.content[:400]

        # the card's own sequence: GET (prefill)…
        get_resp = self._get(auth_client, test_organisation.id)
        assert get_resp.status_code == 200
        prefilled = get_resp.json()
        # …the prefilled values are the STORED values (the basis of
        # the card's next PATCH — the '' fallback never fires)
        assert prefilled.get("access_point_url") == (
            "https://api.storecove.com"
        ), (
            "the prefill must carry the stored URL (the audits' "
            "round-trip: an empty prefill wipes it on the next save)"
        )
        assert prefilled.get("access_point_legal_entity_id") == "123456"

        # …an unrelated save (auto_transmit flip) — the card PATCHes
        # every field it holds, both AP fields included
        save_resp = self._patch(
            auth_client,
            test_organisation.id,
            {
                "auto_transmit": True,
                "access_point_url": prefilled.get("access_point_url") or "",
                "access_point_legal_entity_id": (
                    prefilled.get("access_point_legal_entity_id") or ""
                ),
            },
        )
        assert save_resp.status_code == 200, save_resp.content[:400]

        from apps.peppol.models import OrganisationPeppolSettings

        settings = OrganisationPeppolSettings.objects.get(
            org_id=test_organisation.id
        )
        assert settings.access_point_api_url == "https://api.storecove.com", (
            "the unrelated save wiped the stored AP URL (the audits' "
            "exact live finding — is_configured flips false)"
        )
        assert settings.access_point_legal_entity_id == "123456"

    def test_b1c_none_when_absent(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        """The honest empty state: a never-configured organisation
        reads ``None`` (never a fabricated URL), and the secrets stay
        write-only."""
        resp = self._get(auth_client, test_organisation.id)
        assert resp.status_code == 200
        body = resp.json()
        assert body.get("access_point_url") is None, (
            "an unconfigured organisation reads None — the card "
            "distinguishes 'never set' from ''"
        )
        assert "access_point_api_key" not in body, (
            "the API key stays write-only (the P263 doctrine)"
        )
