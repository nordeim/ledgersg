"""P209/INTEGRATION — the dashboard threshold rename (R9-L8, the
2026-12-13 audit report 2's Low — the P208 forward register's row).

The audit's finding: the dashboard body carries
``gst_threshold_amount: "SGD 1,300.15"`` beside
``gst_threshold_limit: "SGD 1,000,000.00"`` — the field named like
the threshold but carrying the CURRENT rolling 12-month turnover.
"Rename to current_turnover or show a percentage with two decimals."

The worse twin found validating at THIS tree: the alerts endpoint
(``/reports/dashboard/alerts/``) emits ``gst_threshold_amount``
carrying a DIFFERENT value — ``str(GST_THRESHOLD_LIMIT)``, the limit
itself. The same key name, two endpoints, two meanings.

The fix: the dashboard's field renames to ``current_turnover``
(the value it actually carries); the alerts endpoint's key renames
to ``gst_threshold_limit`` (its own value);
``gst_threshold_status`` / ``gst_threshold_utilization`` (already
the integer percent, correctly named) unchanged; the web sweep (the
zod schema, the render line, the mocks) rides the same wave.

This suite pins:

1. the dashboard body carries ``current_turnover`` — and NOT
   ``gst_threshold_amount`` (the misnomer is gone);
2. the alerts body carries ``gst_threshold_limit`` — and NOT
   ``gst_threshold_amount`` (the twin misnomer is gone);
3. the trio controls: status / utilization / limit unchanged on the
   dashboard (the correctly-named family stays);
4. the empty-dashboard shape (the degraded availability envelope)
   is renamed consistently;
5. the utilization stays the integer percent (the audit's own
   "percentage" observation — the field already carries it, named
   correctly).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db


def test_dashboard_body_carries_current_turnover(
    auth_client: APIClient,
    test_organisation: Organisation,
) -> None:
    """The dashboard metrics envelope: ``current_turnover`` in, the
    misnomer ``gst_threshold_amount`` out."""
    response = auth_client.get(
        f"/api/v1/{test_organisation.id}/reports/dashboard/metrics/"
    )

    assert response.status_code == 200, response.status_code
    body = response.data
    assert "current_turnover" in body, sorted(body.keys())
    assert "gst_threshold_amount" not in body, sorted(body.keys())


def test_dashboard_trio_controls_unchanged(
    auth_client: APIClient,
    test_organisation: Organisation,
) -> None:
    """The correctly-named family stays byte-identical: status, the
    integer-percent utilization, the limit."""
    response = auth_client.get(
        f"/api/v1/{test_organisation.id}/reports/dashboard/metrics/"
    )

    assert response.status_code == 200, response.status_code
    body = response.data
    assert body["gst_threshold_status"] in {"SAFE", "WARNING", "CRITICAL"}, body
    assert isinstance(body["gst_threshold_utilization"], int), body
    assert 0 <= body["gst_threshold_utilization"] <= 100, body
    assert body["gst_threshold_limit"] == "SGD 1,000,000.00", body
    assert str(body["current_turnover"]).startswith("SGD "), body


def test_alerts_body_carries_gst_threshold_limit(
    auth_client: APIClient,
    test_organisation: Organisation,
) -> None:
    """The alerts envelope: the twin misnomer (which carried the LIMIT
    under the amount's name) becomes ``gst_threshold_limit`` — its own
    value under its own name."""
    response = auth_client.get(
        f"/api/v1/{test_organisation.id}/reports/dashboard/alerts/"
    )

    assert response.status_code == 200, response.status_code
    body = response.data
    assert "gst_threshold_limit" in body, sorted(body.keys())
    assert "gst_threshold_amount" not in body, sorted(body.keys())
    assert body["gst_threshold_limit"] == "1000000.00", body


def test_the_empty_dashboard_shape_is_renamed_consistently() -> None:
    """The degraded-availability envelope (the service's own empty
    shape) is renamed the same way — the availability path never
    resurrects the misnomer."""
    from apps.reporting.services.dashboard_service import DashboardService

    empty = DashboardService()._get_empty_dashboard()  # noqa: SLF001 — the availability contract's own shape
    assert "current_turnover" in empty, sorted(empty.keys())
    assert "gst_threshold_amount" not in empty, sorted(empty.keys())
    assert empty["current_turnover"] == "SGD 0.00", empty
    assert empty["gst_threshold_limit"] == "SGD 1,000,000.00", empty


def test_the_service_source_parity_row() -> None:
    """The source-parity control: the service's own
    ``query_gst_threshold_status`` keeps its internal keys (the
    rename is the ENVELOPE's, not the computation's — the internal
    contract is the service's own)."""
    from apps.reporting.services.dashboard_service import DashboardService

    assert hasattr(DashboardService, "query_gst_threshold_status")
    assert hasattr(DashboardService, "GST_THRESHOLD_LIMIT")
