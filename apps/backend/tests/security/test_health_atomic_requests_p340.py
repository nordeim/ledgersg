"""
P340 / A1 (audit 2026-12-31_2 C-02; set A's R-2) — the health check's
503 must be reachable under ``ATOMIC_REQUESTS=True``.

The defect: Django's per-request ``atomic()`` wrapper opens the
transaction BEFORE the view runs, so a database that is down fails the
wrapper's own SAVEPOINT/BEGIN — the view's ``try`` never executes and
the caller receives a 500 instead of the documented 503 JSON (the
``audit_emit`` block — "meaningful EXACTLY when the DB is down" — is
lost with it). The pre-existing hygiene test patched ``connection.cursor``
with the connection already open and the wrapper already entered, so
this path had no test.

The fix: ``@transaction.non_atomic_requests`` on the OUTER view callable
(applied after ``@api_view``, because Django's handler inspects the
callable ``as_view()`` returns). The tenant middleware already exempts
the path (``tenant_context.py``), so the view is the only transaction
opener left on it.
"""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest
from django.db import OperationalError, connections
from django.test import Client


@pytest.mark.django_db
def test_health_answers_503_json_when_the_db_is_down_under_atomic_requests(db: None) -> None:
    """
    Through the REAL request path (middleware stack + the handler's
    atomic wrapper) with the per-database ``ATOMIC_REQUESTS`` posture
    the base settings ship: a dead database must surface as the typed
    503 body, never a 500.
    """
    assert connections["default"].settings_dict.get("ATOMIC_REQUESTS") is True, (
        "the base DATABASES posture is ATOMIC_REQUESTS=True — this test "
        "exercises that exact wrapper"
    )
    client = Client(raise_request_exception=False)

    with patch(
        "django.db.connection.cursor",
        side_effect=OperationalError("connection refused: SECRET-HOSTNAME-LEAK-12345"),
    ):
        response = client.get("/api/v1/health/")

    assert response.status_code == 503, (
        f"expected the documented 503, got {response.status_code}: {response.content[:300]!r}"
    )
    body = json.loads(response.content)
    assert body["status"] == "unhealthy"
    assert body["database"] == "disconnected"
    assert "SECRET-HOSTNAME-LEAK-12345" not in response.content.decode("utf-8", "replace")
    # P134: the outage-world block the operator alarms on must ride the 503.
    assert "audit_emit" in body, body


def test_health_view_is_marked_non_atomic_for_get() -> None:
    """
    The structural pin: Django's handler honours ``non_atomic_requests``
    only on the callable ``as_view()`` returns — a decorator applied
    beneath ``@api_view`` would be silently ignored.
    """
    from django.urls import resolve

    match = resolve("/api/v1/health/")
    view = match.func
    # Django >= 6 marks the view with ``_non_atomic_requests`` (a set of
    # db aliases); older releases used ``non_atomic_requests`` (methods).
    marked = getattr(view, "_non_atomic_requests", None)
    if marked is None:
        marked = getattr(view, "non_atomic_requests", set())
    assert marked, (
        "health_check must carry transaction.non_atomic_requests on the "
        f"outer view callable (found {marked!r})"
    )
