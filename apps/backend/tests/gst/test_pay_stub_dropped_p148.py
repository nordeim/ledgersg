"""P148 / Leg B — the pay-stub product call (audit 1's M-10, the
P147-forward-registered decision).

The finding: ``POST /api/v1/orgs/{org}/gst/returns/{id}/pay/`` could
never succeed — the service is an honest stub (``gst.return`` has NO
payment columns; the old implementation wrote phantom attributes that
``save()`` silently discarded). A route that can never succeed is a
lie in the API contract; the audit's own recommendation (registered in
the P147 plan's §4): drop the dead route until the payment rung ships
a real implementation (the payment columns + the gateway seam).

This suite pins the REMOVAL (RED while the stub stands): the URL
pattern, the view, the serializer, and the service method are all
gone. The payment rung's tests return with the real rung.
"""

from pathlib import Path

import pytest

pytestmark = pytest.mark.django_db

APPS = Path("apps")
URLS = APPS / "gst/urls.py"
VIEWS = APPS / "gst/views.py"
SERIALIZERS = APPS / "gst/serializers.py"
SERVICE = APPS / "gst/services/return_service.py"


class TestPayStubDroppedP148:
    def test_the_dead_pay_route_is_gone(self):
        """The URL pattern, the view, the serializer, and the service
        method — the whole stub family removed together (a half-dropped
        stub is worse than the honest 400)."""
        urls = URLS.read_text(encoding="utf-8")
        assert "/pay/" not in urls, (
            "the dead pay route is gone (the payment rung returns with "
            "a real implementation)"
        )
        views = VIEWS.read_text(encoding="utf-8")
        assert "GSTReturnPayView" not in views, "the view is gone"
        serializers = SERIALIZERS.read_text(encoding="utf-8")
        assert "GSTReturnPaymentSerializer" not in serializers, (
            "the serializer is gone"
        )
        service = SERVICE.read_text(encoding="utf-8")
        assert "def pay_return" not in service, "the stub service is gone"

    def test_the_file_family_census_is_untouched(self):
        """The removal is CODE-ONLY: the view file still carries its
        neighbours (the filing + the status routes ride on)."""
        urls = URLS.read_text(encoding="utf-8")
        assert "returns/" in urls, "the return routes stand"
        views = VIEWS.read_text(encoding="utf-8")
        assert "class GSTReturnDetailView" in views or "FileView" in views, (
            "the return views stand"
        )
