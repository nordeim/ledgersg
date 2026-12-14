"""P196 / audit report 1's L-7 — the format-only UEN disclosure.

The 2026-12-12 independent audit (report 1, L-7): "UEN ``202412345K``
and GST no. ``M90012345X`` (arbitrary check letters) were accepted for
a new org." The recommended fix: "If a public checksum exists for the
UEN, enforce it; otherwise document 'format-only' in the UI."

The finding validated at source (this cycle's own read + the live
re-fetch): the validators' own honesty note already minutes the posture
(``apps/core/validators.py``: "FORMAT validation only. The ACRA
check-letter algorithm is not an officially published specification —
inventing one would reject valid numbers. Checksum verification is a
recorded P16 decision pending the official algorithm."). Re-fetched
live THIS cycle: the algorithm remains unpublished (the python-stdnum
UEN module, the UEN-format guides and the verification vendors all
state the final check alphabet is computed but Singapore has never
published the formula; the third-party reverse-engineered validators
exist, but an unverified algorithm must never become the basis for
REFUSING a number an operator may legitimately hold). The P16 minute
stands — the deliverable is the DISCLOSURE, not a checksum:

- the refusal copy names the format-only scope (a rejected format is
  a FORMAT rejection — the operator is told exactly what was and was
  not verified);
- the acceptance of the audit's own arbitrary-check-letter examples is
  PINNED, so no future wave "tightens" into an invented checksum by
  accident;
- the web org-creation helper copy carries the same note (the UI half
  of the audit's ask — pinned on the vitest side).

The 3 rows: 1 acceptance pin · 1 refusal-scope (create) · 1
refusal-scope (the PATCH normalizer).
"""

from __future__ import annotations

import pytest
from rest_framework import status

pytestmark = pytest.mark.django_db

ORG_URL = "/api/v1/organisations/"


def _org_payload(uen: str, gst: str) -> dict:
    return {
        "name": "P196 Format Disclosure Org",
        "uen": uen,
        "entity_type": "PRIVATE_LIMITED",
        "gst_registered": True,
        "gst_reg_number": gst,
        "gst_reg_date": "2026-01-01",
        "fy_start_month": 1,
        "base_currency": "SGD",
    }


class TestTheAcceptancePins:
    def test_the_audit_live_examples_stay_accepted(self, auth_client) -> None:
        """The format-only posture, PINNED: the audit's own live
        examples — arbitrary check letters on a valid FORMAT — are
        accepted at the org-creation seam (the control row: no future
        wave may tighten into an invented checksum; the P16 row lands
        when ACRA publishes the algorithm)."""
        payload = _org_payload("202412345K", "M90012345X")
        response = auth_client.post(ORG_URL, payload, format="json")
        assert response.status_code == status.HTTP_201_CREATED, response.data
        assert response.data["uen"] == "202412345K"
        assert response.data["gst_reg_number"] == "M90012345X"


class TestTheRefusalScope:
    def test_the_create_refusal_names_the_format_only_scope(self, auth_client) -> None:
        """A format-invalid UEN is refused (the P14/M-1 gate) with the
        message carrying the P196 scope note — the operator is told
        exactly what was checked (the ACRA FORMAT) and what is NOT
        verified (the check letter against official records)."""
        payload = _org_payload("garbage!!", "M12345678K")
        response = auth_client.post(ORG_URL, payload, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        message = str(
            response.data["error"]["details"]["field_errors"]["uen"]
        )  # P209 in-step: the unified envelope path
        assert "format" in message.lower()
        assert "not verified" in message.lower(), (
            "the P196 disclosure: the refusal names the format-only scope "
            f"— got {message!r}"
        )

    def test_the_patch_normalizer_names_the_scope_too(self, auth_client, test_organisation) -> None:
        """The PATCH path's normalizer (P17/BE-M3) carries the same
        scope note — every write surface tells the same truth."""
        response = auth_client.patch(
            f"/api/v1/{test_organisation.id}/",
            {"uen": "also-garbage!!"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        message = str(
            response.data["error"]["details"]["field_errors"]["uen"]
        )  # P209 in-step: the unified envelope path
        assert "not verified" in message.lower()
