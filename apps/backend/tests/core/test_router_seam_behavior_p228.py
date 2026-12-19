"""P228 / Leg A — the core-seam behavioral gate (W9b) + the
date-deterministic alert row (W9a): the test-debt closure.

The findings (confirmed at source this session):
(W9b) the P227 core seam (``_load_core_org_patterns``) is pinned by
SOURCE-TEXT rows only — no test DRIVES the seam through its two arms
(unlike the P226 module seam's behavioral rows). A refactor that
keeps the strings but breaks the behavior passes.

(W9a) the P226 alert gate's key assertion is conditionally vacuous
(``if gst_alert is not None:`` — on run dates outside the 14-day
window the row asserts nothing about the alert).

The fix: this module drives the seam's both arms (the p226 pattern
— a poisoned ``apps.core.urls`` import: a module that imports but
LACKS the ``org_scoped_urlpatterns`` name raises ImportError at the
from-import, the exact lost-name shape the seam guards) and asserts
the alert's presence/absence deterministically on ANY run date (the
expected window computed from ``last_ended_prescribed_period``
itself, an anchor-pair sweep: one date inside, one outside).

These rows are GREEN-on-arrival test-debt closures: the behaviors
are correct at the unfixed tree (the P227 fix landed); the rows pin
them against regression (the audit's own "no behavioral test
exists" gap).
"""

from __future__ import annotations

import sys
import types
import uuid
from datetime import date, datetime

import pytest
from django.core.cache import cache
from django.test import override_settings
from django.utils import timezone

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


class TestCoreSeamBehaviorP228:
    """W9b: the core seam's both arms, DRIVEN."""

    def test_a_lost_name_re_raises_outside_the_tolerant_profile(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The lost-``org_scoped_urlpatterns`` shape: a module that
        imports but lacks the name raises ImportError at the
        from-import — outside the tolerant profile the seam must
        re-raise (a loud boot, never a partial API behind a green
        health check)."""
        import logging

        from config import urls as config_urls

        poisoned = types.ModuleType("apps.core.urls")
        monkeypatch.setitem(sys.modules, "apps.core.urls", poisoned)
        with override_settings(URLCONF_TOLERANT_IMPORTS=False):
            logger = logging.getLogger("ledgersg")
            events: list[str] = []
            handler = logging.Handler()
            monkeypatch.setattr(
                handler, "emit", lambda record: events.append(record.getMessage())
            )
            logger.addHandler(handler)
            try:
                with pytest.raises(ImportError):
                    config_urls._load_core_org_patterns()
                assert events, (
                    "the lost-name failure must LOG at ERROR (the operator-visible signal)"
                )
            finally:
                logger.removeHandler(handler)

    def test_a_lost_name_is_tolerated_inside_the_tolerant_profile(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Inside the tolerant profile (config.settings.testing), the
        lost-name failure logs at ERROR and returns None — the boot
        stays up, the census gate carries the detection."""
        import logging

        from config import urls as config_urls

        poisoned = types.ModuleType("apps.core.urls")
        monkeypatch.setitem(sys.modules, "apps.core.urls", poisoned)
        with override_settings(URLCONF_TOLERANT_IMPORTS=True):
            logger = logging.getLogger("ledgersg")
            events: list[str] = []
            handler = logging.Handler()
            monkeypatch.setattr(
                handler, "emit", lambda record: events.append(record.getMessage())
            )
            logger.addHandler(handler)
            try:
                entry = config_urls._load_core_org_patterns()
                assert entry is None, (
                    "the tolerant profile returns None (the boot stays "
                    "up) — never a half-built include"
                )
                assert events, "the tolerant path still logs at ERROR"
            finally:
                logger.removeHandler(handler)

    def test_the_healthy_core_module_mounts_its_patterns(self) -> None:
        """The control: the real ``apps.core.urls`` mounts the
        org-scoped patterns (the census's own six route names)."""
        from config import urls as config_urls

        entry = config_urls._load_core_org_patterns()
        assert entry is not None, (
            "the healthy core module must mount its org-scoped "
            "patterns (a None here unmounts the whole core API)"
        )


def _make_org(frequency: str, offset: int | None) -> Organisation:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"seamp228_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P228 Seam Tester",
        is_active=True,
    )
    org = Organisation.objects.create(
        name=f"P228 {frequency} org",
        uen="T228SB" + uuid.uuid4().hex[:4].upper(),
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
        gst_filing_frequency=frequency,
        gst_prescribed_offset_months=offset,
    )
    Role.objects.create(org=org, name="Owner", description="Full access")
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=Role.objects.get(org=org),
        is_default=True,
        invited_at=date(2024, 1, 1),
        accepted_at=timezone.make_aware(datetime(2024, 1, 1)),
    )
    return org


class TestAlertDeterminismP228:
    """W9a: the alert assertion is deterministic on ANY run date —
    the expected presence computed from the anchor arithmetic, an
    inside/outside pair swept."""

    @pytest.mark.parametrize(
        ("anchor", "expected_present"),
        [
            (date(2026, 12, 20), True),  # 11 days before 2026-12-31
            (date(2026, 6, 15), False),  # 15 days before 2026-06-30
        ],
    )
    def test_the_alert_presence_matches_the_window_arithmetic(
        self, anchor: date, expected_present: bool
    ) -> None:
        """The date-deterministic row the p226 gate's conditional
        guard left vacuous: for each anchor, the alert's presence
        must match ``0 < days_remaining <= 14`` of the LAST ENDED
        period's due date — computed through the same helper the
        service uses, asserted on both sides of the window."""
        from apps.gst.services.return_service import (
            GSTReturnService,
        )

        org = _make_org("MONTHLY", None)
        cache.clear()
        _, _, upcoming_due = GSTReturnService.last_ended_prescribed_period("MONTHLY", None, anchor)
        days = (upcoming_due - anchor).days
        # the expectation is DERIVED, not restated: the helper's own
        # window arithmetic decides presence
        assert (0 < days <= 14) == expected_present, (
            f"the fixture drifted: anchor {anchor} is {days} days out "
            f"(expected the {'inside' if expected_present else 'outside'} "
            "shape) — re-aim the parametrize pair, the window is the "
            "contract"
        )
        data = DashboardService().get_dashboard_data(str(org.id), today=anchor)
        alert = next(
            (a for a in data["compliance_alerts"] if a.get("id", "").startswith("gst_filing")),
            None,
        )
        assert (alert is not None) == expected_present, (
            f"anchor {anchor} ({days} days out): the alert presence "
            f"must be {expected_present}, got "
            f"{alert['message'] if alert else 'no alert'}"
        )
