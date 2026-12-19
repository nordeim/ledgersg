"""P263 TDD module (Wave B4/B6) — the coverage view's typed input
contract and the AP onboarding fields (the 2026-12-19 audit cohort's
M01(r12)/AUDIT-M03 and OPS-01/H04/API-H03 arms).

The validated bugs (this sandbox, source-confirmed):

1. ``InvoiceNowCoverageView._get_return`` feeds the raw
   ``?return_id=`` string to ``qs.filter(id=return_id)`` — a
   malformed non-UUID value raises Django's ``ValidationError``
   inside the ORM lookup and surfaces as **HTTP 500** (the reports'
   live probe: ``?return_id=not-a-uuid`` → 500 ``internal_error``).
   A well-formed but foreign/unknown return currently raises the
   403 ``UnauthorizedOrgAccess`` shape — the honest miss is the 404
   family (the resource does not exist for this caller).
2. ``PeppolSettingsSerializer`` declares no AP credential fields —
   a PATCH carrying ``access_point_url`` / ``access_point_api_key`` /
   ``access_point_legal_entity_id`` returns ``updated_fields: []``
   (plain DRF drops undeclared keys): the tenant-facing onboarding
   is a silent no-op while the model CARRIES the columns.

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P263.md`` §2 Wave B.
"""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest

pytestmark = pytest.mark.django_db


@pytest.fixture
def coverage_return(test_organisation: Any) -> Any:
    from apps.core.models import GSTReturn

    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 3, 31),
        filing_due_date=date(2026, 4, 30),
    )


def _url(org_id: Any, return_id: Any = None) -> str:
    base = f"/api/v1/{org_id}/peppol/invoice-now-coverage/"
    if return_id:
        return f"{base}?return_id={return_id}"
    return base


class TestCoverageReturnIdContractP263:
    """B4 — the typed UUID boundary (never a 500)."""

    def test_b4a_the_malformed_return_id_is_a_typed_400(
        self, auth_client: Any, test_organisation: Any, coverage_return: Any
    ) -> None:
        resp = auth_client.get(
            _url(test_organisation.id, "not-a-uuid"), format="json"
        )
        assert resp.status_code == 400, (
            f"P263 b4a RED: a malformed return_id must be a typed 400 "
            f"(got {resp.status_code} — the pre-fix shape fed the raw "
            "string to the UUID ORM filter and crashed 500)"
        )
        body = resp.json()
        assert body["error"]["code"] == "coverage_invalid_return_id"

    def test_b4b_the_unknown_return_id_is_the_404_family(
        self, auth_client: Any, test_organisation: Any, coverage_return: Any
    ) -> None:
        import uuid as uuid_mod

        resp = auth_client.get(
            _url(test_organisation.id, str(uuid_mod.uuid4())), format="json"
        )
        assert resp.status_code == 404, (
            "a well-formed but unknown return is the honest miss (the "
            f"404 family — got {resp.status_code})"
        )

    def test_b4c_the_own_return_still_reads(
        self, auth_client: Any, test_organisation: Any, coverage_return: Any
    ) -> None:
        resp = auth_client.get(
            _url(test_organisation.id, coverage_return.id), format="json"
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["return"]["filing_due_date"] == "2026-04-30"


class TestApOnboardingFieldsP263:
    """B6 — the AP onboarding PATCH is a real write, never a no-op."""

    def _patch(self, auth_client: Any, org_id: Any, payload: dict[str, Any]) -> Any:
        return auth_client.patch(
            f"/api/v1/{org_id}/peppol/settings/",
            data=payload,
            format="json",
        )

    def test_b6a_the_ap_fields_land(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        resp = self._patch(
            auth_client,
            test_organisation.id,
            {
                "access_point_url": "https://api.storecove.com",
                "access_point_api_key": "sk-live-p263-probe",
                "access_point_legal_entity_id": "123456",
            },
        )
        assert resp.status_code == 200, resp.content[:400]
        body = resp.json()
        for field in (
            "access_point_url",
            "access_point_api_key",
            "access_point_legal_entity_id",
        ):
            assert field in body["updated_fields"], (
                f"P263 b6a RED: the AP field '{field}' must be a real "
                f"write (updated_fields: {body['updated_fields']} — the "
                "pre-fix PATCH silently dropped undeclared keys)"
            )

    def test_b6b_the_key_never_reads_back(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        """The write-only doctrine: the secret lands, never renders."""
        from apps.peppol.models import OrganisationPeppolSettings

        resp = self._patch(
            auth_client,
            test_organisation.id,
            {"access_point_api_key": "sk-live-p263-probe"},
        )
        assert resp.status_code == 200, resp.content[:400]
        body = resp.json()
        assert "sk-live-p263-probe" not in str(body), (
            "the API key must never render in the response (the "
            "write-only doctrine)"
        )
        settings = OrganisationPeppolSettings.objects.get(
            org_id=test_organisation.id
        )
        # the key lands SEALED (the model's at-rest encryption — the
        # reports' "seal secrets at rest" acceptance): never the
        # plaintext in the column
        assert settings.access_point_api_key.startswith("enc:"), (
            "the API key must be encrypted at rest (the model's own "
            "sealing — the plaintext never lands in the column)"
        )

    def test_b6c_the_http_url_refuses(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        """The AP endpoint is HTTPS-only (the credential carrier)."""
        resp = self._patch(
            auth_client,
            test_organisation.id,
            {"access_point_url": "http://api.insecure.example/"},
        )
        assert resp.status_code == 400, (
            "a plaintext AP URL must refuse typed (the credential "
            f"carrier is HTTPS-only — got {resp.status_code})"
        )

    def test_b6d_the_legal_entity_id_is_numeric(
        self, auth_client: Any, test_organisation: Any
    ) -> None:
        """The Storecove legalEntityId is numeric (the real
        DocumentSubmission contract)."""
        resp = self._patch(
            auth_client,
            test_organisation.id,
            {"access_point_legal_entity_id": "not-numeric"},
        )
        assert resp.status_code == 400
