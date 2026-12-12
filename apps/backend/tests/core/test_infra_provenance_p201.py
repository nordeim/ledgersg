"""P201 (audits 2026-12-12_5 R5-I4 / _6 LSG-L-01) — the health and
API-root bodies hardcoded ``"version": "1.0.0"`` with no build
provenance — two literals that drift from the shipped build and
attest nothing. The fix: the version derives from the installed
package (pyproject's single source), and a ``LEDGERSG_BUILD_SHA`` env
knob (the CI/image build injects it) surfaces as ``build_sha`` on
the health body when present — additive, absent when unset.
"""

import pytest
from django.test import override_settings
from rest_framework.test import APIClient


def _client() -> APIClient:
    return APIClient(raise_request_exception=False)


class TestHealthVersionProvenanceP201:
    @pytest.mark.django_db
    def test_health_version_derives_from_the_installed_package(self) -> None:
        """RED for R5-I4/LSG-L-01: the pre-fix body hardcoded
        "1.0.0" — a literal that attests nothing about the build."""
        from importlib.metadata import version as pkg_version

        client = _client()
        response = client.get("/api/v1/health/")
        assert response.status_code == 200
        assert response.json()["version"] == pkg_version("ledgersg-api"), (
            "the health version derives from the installed package — "
            "pyproject's single source of truth"
        )

    @pytest.mark.django_db
    def test_the_api_root_version_derives_the_same_way(self) -> None:
        from importlib.metadata import version as pkg_version

        client = _client()
        response = client.get("/api/v1/")
        assert response.status_code == 200
        assert response.json()["version"] == pkg_version("ledgersg-api")

    @pytest.mark.django_db
    @override_settings(LEDGERSG_BUILD_SHA="abc1234def")
    def test_the_build_sha_surfaces_when_set(self) -> None:
        client = _client()
        response = client.get("/api/v1/health/")
        assert response.status_code == 200
        assert response.json()["build_sha"] == "abc1234def"

    @pytest.mark.django_db
    def test_the_build_sha_is_absent_when_unset(self) -> None:
        """The default posture: no knob, no key — the additive
        contract (every standing pin survives byte-identical)."""
        client = _client()
        response = client.get("/api/v1/health/")
        assert response.status_code == 200
        assert "build_sha" not in response.json()
