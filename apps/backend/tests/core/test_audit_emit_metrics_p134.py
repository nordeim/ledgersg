"""P134 / audit-2 M-02 rider: the audit-emit METRICS seam (RED-first).

The P132 sprint shipped the classification table + the four critical
flips (DEPLOYMENT §12.7). The remaining rider: "metric/alert on all
emit failures" — an emit failure (the silent fail-open drop) must
become an OPERATIONS-VISIBLE number.

The design (the P134 plan §C): a PROCESS-LOCAL counter registry +
the health-endpoint ``audit_emit`` block — NOT a DB-backed metric
(the observability-outage trap: a DB-backed counter dies with the DB
outage it measures; the health surface is the honest seam for this
stack, which has no Prometheus today).

The contract this file pins:
- **the registry** — ``common.audit_metrics``: ``emit_total`` /
  ``emit_failed`` / ``emit_failed_critical`` counters with a
  monotonic ``snapshot()`` accessor and a ``reset()`` for test
  isolation;
- **the emit wiring** — a successful emit increments ``total``; a
  fail-open failure increments ``total`` + ``failed``; a critical
  failure ALSO increments ``failed_critical`` (the fail-open/
  fail-closed doctrine itself untouched — P126's contract stands);
- **the health surface** — the healthy AND the unhealthy bodies both
  carry the additive ``audit_emit`` block
  ``{"total": N, "failed": M, "failed_critical": K}`` (the emission
  counters are meaningful even when the DB is down — exactly the
  outage class they measure); the operator/poller alarm convention
  is ``failed`` growth > 0;
- **the unauthenticated-surface doctrine holds** — aggregate counts
  only: no payloads, no org identifiers.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING
from unittest import mock

import pytest

from apps.core.models import AuditEventLog, UserOrganisation

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _reset_counters():
    """The registry's reset() — test isolation (the counters are
    process-local state; each test starts from zero)."""
    from common.audit_metrics import reset

    reset()
    yield
    reset()


def _successful_emit_shape(test_user, membership):
    """A genuinely-landing emission: the P96 live-row doctrine — the
    org derives from the audited entity row itself
    (core.user_organisation is emission-whitelisted)."""
    return AuditEventLog.emit(
        user_id=test_user.id,
        action="UPDATE",
        entity_schema="core",
        entity_table="user_organisation",
        entity_id=membership.id,
    )


class TestTheRegistry:
    def test_the_registry_exposes_the_snapshot_shape(self) -> None:
        """RED: common.audit_metrics exposes emit_total /
        emit_failed / emit_failed_critical + the snapshot accessor."""
        from common.audit_metrics import snapshot

        snap = snapshot()
        assert set(snap.keys()) == {"emit_total", "emit_failed", "emit_failed_critical"}, snap

    def test_the_snapshot_is_a_copy_not_the_live_dict(self) -> None:
        """The accessor returns a copy — a read cannot mutate the
        registry (the counter arithmetic stays single-writer: the
        emit path alone increments)."""
        from common.audit_metrics import snapshot

        first = snapshot()
        first["emit_total"] = 999  # a caller-side scribble
        assert snapshot()["emit_total"] != 999


class TestTheEmitWiring:
    def test_a_successful_emit_increments_total_only(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The happy path: the row lands (the P126 happy-path shape),
        the id returns, total +1, failed untouched."""
        from common.audit_metrics import snapshot

        membership = UserOrganisation.objects.filter(
            org=test_organisation, user=test_user
        ).first()
        row_id = _successful_emit_shape(test_user, membership)

        assert row_id is not None, "the emission must land (the P126 happy path)"
        snap = snapshot()
        assert snap["emit_total"] == 1, snap
        assert snap["emit_failed"] == 0, snap
        assert snap["emit_failed_critical"] == 0, snap

    def test_a_fail_open_failure_increments_total_and_failed(self) -> None:
        """The rider's own subject: the fail-open drop (the cursor
        down, critical=False) is counted — the silent drop becomes an
        operations-visible number."""
        from common.audit_metrics import snapshot

        with mock.patch(
            "apps.core.models.audit_event_log.connection.cursor",
            side_effect=RuntimeError("append_event down (P134 test)"),
        ):
            result = AuditEventLog.emit(
                user_id=None,
                action="LOGIN",
                entity_schema="core",
                entity_table="app_user",
                entity_id=None,
            )
        assert result is None  # the fail-open swallow stands (P126)

        snap = snapshot()
        assert snap["emit_total"] == 1, snap
        assert snap["emit_failed"] == 1, snap
        assert snap["emit_failed_critical"] == 0, snap

    def test_a_critical_failure_also_increments_failed_critical(self) -> None:
        """The fail-closed shape (P126): the re-raise stands, and the
        critical failure is counted in its own bucket (the operator's
        alarm priority)."""
        from common.audit_metrics import snapshot

        with mock.patch(
            "apps.core.models.audit_event_log.connection.cursor",
            side_effect=RuntimeError("append_event down (P134 test)"),
        ), pytest.raises(RuntimeError, match="append_event down"):
            AuditEventLog.emit(
                user_id=None,
                action="ROLE_CHANGE",
                entity_schema="core",
                entity_table="user_organisation",
                entity_id=None,
                critical=True,
            )

        snap = snapshot()
        assert snap["emit_total"] == 1, snap
        assert snap["emit_failed"] == 1, snap
        assert snap["emit_failed_critical"] == 1, snap


class TestTheHealthSurface:
    def test_the_healthy_body_carries_the_audit_emit_block(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """RED: the health answer gains the additive audit_emit block —
        the counts at answer time (today: absent → RED)."""
        from django.test import RequestFactory

        from common.audit_metrics import snapshot
        from config.urls import health_check

        membership = UserOrganisation.objects.filter(
            org=test_organisation, user=test_user
        ).first()
        _successful_emit_shape(test_user, membership)

        request = RequestFactory().get("/api/v1/health/")
        response = health_check(request)

        assert response.status_code == 200, response.content
        body = json.loads(response.content)
        assert "audit_emit" in body, body
        assert body["audit_emit"] == {
            "emit_total": snapshot()["emit_total"],
            "emit_failed": snapshot()["emit_failed"],
            "emit_failed_critical": snapshot()["emit_failed_critical"],
        }, body

    def test_the_unhealthy_body_also_carries_the_block(self) -> None:
        """The outage-shape pin: the DB-down body carries the counts
        too — the emission counters are meaningful exactly when the DB
        is down (the outage class they measure); a DB-backed metric
        would die with it."""
        from django.test import RequestFactory

        from common.audit_metrics import increment
        from config.urls import health_check

        increment("emit_failed")
        increment("emit_failed_critical")

        request = RequestFactory().get("/api/v1/health/")
        with mock.patch(
            "django.db.connection.cursor",
            side_effect=RuntimeError("connection refused (P134 test)"),
        ):
            response = health_check(request)

        assert response.status_code == 503, response.content
        body = json.loads(response.content)
        assert body["audit_emit"] == {
            "emit_total": 0,
            "emit_failed": 1,
            "emit_failed_critical": 1,
        }, body

    def test_the_block_carries_aggregate_counts_only(self) -> None:
        """The unauthenticated-surface doctrine: the block is three
        aggregate integers — no payloads, no org identifiers, no user
        identifiers (the P13/B-14 hygiene the health surface holds)."""
        from django.test import RequestFactory

        from config.urls import health_check

        request = RequestFactory().get("/api/v1/health/")
        response = health_check(request)
        body = json.loads(response.content)
        block = body["audit_emit"]
        assert all(isinstance(v, int) for v in block.values()), block
        assert set(block.keys()) == {
            "emit_total",
            "emit_failed",
            "emit_failed_critical",
        }, block
