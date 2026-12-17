"""P236 / Leg A — the health body's build_sha shape gate (V11).

The 2026-12-17 audit reports' provenance-disclosure row (report 1's
LSG11-I01, report 3's LSG14-L02), validated at source this session:
when the deploy injects ``LEDGERSG_BUILD_SHA`` and
``HEALTH_DETAIL_TOKEN`` is unset, the UNAUTHENTICATED body publishes
the full 40-char commit SHA. The P193 detail gate already exists —
the remaining tightening is the ungated body's shape: the public
body carries the 8-char short form; the detail-gated body (the
matching ``X-Health-Token`` header) keeps the full SHA.

The rows: t5a (the ungated public body shortens — RED on the unfixed
tree: 40 chars) · t5b (the detail-gated body keeps the full SHA) ·
t5c (the local default — no injected SHA — keeps the key absent, the
additive contract).
"""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest
from django.test import RequestFactory

FULL_SHA = "a19e9a7e1234567890abcdef1234567890abcdef1234"


def _health_body(token: str = "", header: str | None = None) -> dict[str, object]:
    """Invoke the health_check view under a patched build SHA and an
    optional HEALTH_DETAIL_TOKEN / X-Health-Token pair."""
    from django.http import HttpHeaders

    from config.urls import health_check

    headers: dict[str, str] = {}
    if header is not None:
        headers["HTTP_X_HEALTH_TOKEN"] = header
    request = RequestFactory().get("/api/v1/health/", **{})
    request.headers = HttpHeaders(headers)
    with (
        patch("django.conf.settings.LEDGERSG_BUILD_SHA", FULL_SHA),
        patch("django.conf.settings.HEALTH_DETAIL_TOKEN", token),
    ):
        response = health_check(request)
    body: dict[str, object] = json.loads(response.content)
    return body


@pytest.mark.django_db
class TestHealthBuildShaShapeP236:
    def test_t5a_ungated_public_body_shortens(self) -> None:
        """A SET HEALTH_DETAIL_TOKEN with NO header → the public body's
        build_sha is the 8-char short form (RED on the unfixed tree:
        the full 40 — the LSG11-I01/LSG14-L02 disclosure)."""
        body = _health_body(token="in-network-secret", header=None)
        sha = body.get("build_sha")
        assert isinstance(sha, str), f"build_sha must render: {body}"
        assert sha == FULL_SHA[:8], (
            f"the ungated public body must carry the 8-char short form, "
            f"got {len(sha)} chars ({sha})"
        )

    def test_t5b_detail_gated_body_keeps_the_full_sha(self) -> None:
        """A set HEALTH_DETAIL_TOKEN + the matching header → the detail
        body keeps the FULL SHA (the in-network healthcheck's own
        channel)."""
        body = _health_body(token="in-network-secret", header="in-network-secret")
        sha = body.get("build_sha")
        assert isinstance(sha, str), f"build_sha must render: {body}"
        assert sha == FULL_SHA, (
            "the detail-gated body keeps the full SHA — the in-network "
            f"probe's channel (got {sha})"
        )

    def test_t5d_unset_token_keeps_the_full_sha(self) -> None:
        """The P193 standing posture: an UNSET token keeps the full body
        (the Docker healthcheck and the sandbox readiness gates read it
        as-is) — the short form applies only when the detail gate is
        armed (a set token) and the caller carries no matching header."""
        body = _health_body(token="", header=None)
        sha = body.get("build_sha")
        assert isinstance(sha, str), f"build_sha must render: {body}"
        assert sha == FULL_SHA, (
            "the unset-token posture keeps the full SHA (the Docker "
            f"healthcheck's own contract — got {sha})"
        )

    def test_t5c_absent_sha_stays_absent(self) -> None:
        """The local/dev default (no injected SHA) keeps the key absent
        — the additive contract, every standing pin intact."""
        from config.urls import health_check

        request = RequestFactory().get("/api/v1/health/")
        with patch("django.conf.settings.LEDGERSG_BUILD_SHA", ""):
            response = health_check(request)
        body = json.loads(response.content)
        assert "build_sha" not in body, (
            "an unset LEDGERSG_BUILD_SHA keeps the key absent"
        )
