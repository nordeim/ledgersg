"""P228 / Leg A — the dashboard cache-anchor gate (W6): the injected
``today`` testability seam must work THROUGH the cached path.

The finding (confirmed at source): ``_get_cache_key`` returns
``dashboard:{org_id}`` regardless of the caller's ``today`` — a
cache HIT returns the wrong-anchor payload, and a compute under an
injected anchor POISONS the 5-minute cache for the production
(default-anchor) caller. The P227 testability seam silently does
not work through the cached path (the p227 gate dodges it with
``cache.clear()``).

The fix: the anchor joins the cache key when provided —
``dashboard:{org_id}`` when ``today`` is None (the production key,
byte-identical — every existing cached row stays valid), and
``dashboard:{org_id}:{today.isoformat()}`` when provided (the
injected-anchor rows live in their own keyspace; the production
cache is never poisoned by a test seam again).
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

import pytest
from django.core.cache import cache

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db

# the anchors: T1 sits INSIDE the 14-day window of a MONTHLY org's
# last-ended period due date (2026-12-20 → Nov period, due 2026-12-31,
# 11 days out — the alert fires, the p227 pin's own shape); T2 sits
# OUTSIDE every MONTHLY window (2026-06-15 → May period, due 2026-06-30,
# 15 days out — no alert).
T1 = date(2026, 12, 20)
T2 = date(2026, 6, 15)


def _make_org() -> Organisation:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"dashp228_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P228 Cache Anchor Tester",
        is_active=True,
    )
    org = Organisation.objects.create(
        name="P228 MONTHLY org",
        uen="T228CA" + uuid.uuid4().hex[:4].upper(),
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
        gst_filing_frequency="MONTHLY",
        gst_prescribed_offset_months=None,
    )
    Role.objects.create(org=org, name="Owner", description="Full access")
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=Role.objects.get(org=org),
        is_default=True,
        invited_at=date(2024, 1, 1),
        accepted_at=date(2024, 1, 1),
    )
    return org


# P235: the typed shape (the tests-tree mypy slice)
def _gst_alert(data: dict[str, Any]) -> dict[str, Any] | None:
    alert: dict[str, Any] | None = next(
        (a for a in data["compliance_alerts"] if a.get("id", "").startswith("gst_filing")),
        None,
    )
    return alert


class TestDashboardCacheAnchorP228:
    """W6: the anchor rides the cache key — no cross-anchor poisoning."""

    def test_an_injected_anchor_never_poisons_the_next_anchor(
        self,
    ) -> None:
        """THE W6 ROW: a compute under T1 (alert fires) followed by a
        compute under T2 (no alert) must see DIFFERENT payloads — the
        current single key serves T2 the T1-poisoned row."""
        org = _make_org()
        cache.clear()
        svc = DashboardService()
        first = svc.get_dashboard_data(str(org.id), today=T1)
        assert _gst_alert(first) is not None, (
            "the T1 anchor must fire the filing alert (11 days out — "
            "the p227 pin's own shape; if this fails the fixture's "
            "window arithmetic changed, not the cache)"
        )
        second = svc.get_dashboard_data(str(org.id), today=T2)
        assert _gst_alert(second) is None, (
            "the T2 anchor must NOT see the T1-poisoned cache row — "
            "injected anchors live in their own keyspace (T2 is 15 "
            "days out: no alert)"
        )

    def test_the_production_keyspace_is_never_poisoned_by_a_seam(
        self,
    ) -> None:
        """An injected-anchor compute must NOT write the production
        key ``dashboard:{org_id}`` — the seam's rows stay out of the
        default caller's cache."""
        org = _make_org()
        cache.clear()
        DashboardService().get_dashboard_data(str(org.id), today=T1)
        assert cache.get(f"dashboard:{org.id}") is None, (
            "the production key must stay unwritten by an "
            "injected-anchor compute (the 5-minute poison the seam "
            "could serve a real caller)"
        )

    def test_the_anchored_row_lives_in_its_own_key(self) -> None:
        """The anchor-suffixed key carries the seam's row (the seam
        CACHES — an anchored caller's second read is served, not
        recomputed)."""
        org = _make_org()
        cache.clear()
        DashboardService().get_dashboard_data(str(org.id), today=T1)
        assert cache.get(f"dashboard:{org.id}:{T1.isoformat()}") is not None, (
            "the anchored compute must cache under "
            f"dashboard:{org.id}:{T1.isoformat()} (its own keyspace)"
        )

    def test_the_default_anchor_keeps_the_production_key(self) -> None:
        """The control: a default call (today=None) caches under the
        production key ``dashboard:{org_id}`` — byte-identical shape,
        every existing cached row stays valid (no deploy-time
        invalidation)."""
        org = _make_org()
        cache.clear()
        DashboardService().get_dashboard_data(str(org.id))
        assert cache.get(f"dashboard:{org.id}") is not None, (
            "the default-anchor compute must keep the production key shape dashboard:{org_id}"
        )
