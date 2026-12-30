"""P334 / Wave F2 — ``wrap_response`` maps EVERY typed refusal once, and
the typed envelope has ONE shape (the P331–P333 diff under fresh eyes).

The decorator short-circuited four classes by hand and let every other
``LedgerSGException`` subclass (``PermissionDenied``, ``UnauthorizedOrgAccess``,
``MfaEnrolmentRequired``, ``TaxPointFiledPeriodAckRequired`` …) fall to
the generic ``except Exception`` arm — an ERROR log with a traceback for
every correctly refused request — before the DRF handler produced the
right envelope anyway. And ``_typed_envelope`` omitted an empty
``details`` key while the handler always emits it: two shapes for one
exception depending on the path. Measured RED on the P333 tree: a
``PermissionDenied`` from a wrapped view logged at ERROR, and the
envelope carried no ``details``.

Fix: one ``except LedgerSGException`` arm mapping through the exception's
own ``status_code``; ``details`` always present (the handler's shape —
the P210 403 pins already read it). The unexpected-exception arm is
unchanged: log + re-raise (the C-04 rollback doctrine).
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

import pytest
from django.test import RequestFactory
from rest_framework import status

from common.exceptions import (
    ImmutabilityError,
    LedgerSGException,
    MfaEnrolmentRequired,
    PermissionDenied,
    TaxPointFiledPeriodAckRequired,
    UnauthorizedOrgAccess,
    ValidationError,
)
from common.views import _typed_envelope, wrap_response

pytestmark = pytest.mark.django_db


def _view_raising(exc: Exception) -> Callable[[Any], Any]:
    @wrap_response
    def view(request: Any) -> Any:  # pragma: no cover - the body raises
        raise exc

    return view


def _call(exc: Exception) -> tuple[Any, dict[str, Any]]:
    response = _view_raising(exc)(RequestFactory().get("/x"))
    return response, response.data["error"]


@pytest.fixture
def views_log() -> Iterator[list[logging.LogRecord]]:
    """Order-proof capture — the P161 idiom (its "full-run root cause").

    Until P334/F9 the TESTING profile's LOGGING carried
    ``disable_existing_loggers: True`` (now ``False``) and a mid-session
    ``dictConfig`` re-run (an in-process ``django.setup()``) marked every
    pre-existing logger ``disabled`` — a
    disabled logger emits NOTHING regardless of handlers or levels, and
    ``caplog`` (a ROOT handler) then sees nothing either way. Measured in
    the first P334 full run: f2b failed after the suite and passed alone,
    and f2a's "no ERROR record" would have been a vacuous pass. The
    capture handler sits on the very logger ``wrap_response`` names and
    the flag is cleared for the duration only (restored in ``finally``).
    """
    logger = logging.getLogger("common.views")
    captured: list[logging.LogRecord] = []

    class _Capture(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            captured.append(record)

    handler = _Capture(level=logging.DEBUG)
    prior_disabled = logger.disabled
    prior_level = logger.level
    logger.disabled = False
    logger.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    try:
        yield captured
    finally:
        logger.removeHandler(handler)
        logger.setLevel(prior_level)
        logger.disabled = prior_disabled


class TestWrapResponseMapsEveryTypedRefusal:
    @pytest.mark.parametrize(
        ("exc", "expected_status"),
        [
            (PermissionDenied("no"), status.HTTP_403_FORBIDDEN),
            (UnauthorizedOrgAccess("no org"), status.HTTP_403_FORBIDDEN),
            (MfaEnrolmentRequired("enrol"), status.HTTP_403_FORBIDDEN),
            (TaxPointFiledPeriodAckRequired("ack"), status.HTTP_409_CONFLICT),
            (ValidationError("bad"), status.HTTP_400_BAD_REQUEST),
            (ImmutabilityError("locked"), status.HTTP_409_CONFLICT),
        ],
    )
    def test_f2a_every_subclass_answers_its_own_status_without_an_error_log(
        self, exc: LedgerSGException, expected_status: int, views_log: list[logging.LogRecord]
    ) -> None:
        response, _ = _call(exc)
        assert response.status_code == expected_status
        assert [r for r in views_log if r.levelno >= logging.ERROR] == [], (
            "an EXPECTED typed refusal is not a server fault — the "
            "pre-P334 arm logged a traceback for every 403/409"
        )
        # the positive control: the capture is LIVE on this very logger —
        # the empty list above is evidence, not a muted channel
        logging.getLogger("common.views").error("p334-control")
        assert [r.getMessage() for r in views_log if r.levelno >= logging.ERROR] == [
            "p334-control"
        ]

    def test_f2b_the_unexpected_exception_still_logs_and_reraises(
        self, views_log: list[logging.LogRecord]
    ) -> None:
        """The C-04 doctrine is untouched: a real fault propagates so the
        ATOMIC_REQUESTS wrapper rolls back — logged once, WITH the
        traceback, on the view's own logger."""
        view = _view_raising(RuntimeError("boom"))
        with pytest.raises(RuntimeError, match="boom"):
            view(RequestFactory().get("/x"))
        errors = [r for r in views_log if r.levelno >= logging.ERROR]
        assert len(errors) == 1
        assert errors[0].exc_info is not None
        assert errors[0].exc_info[0] is RuntimeError


class TestTheTypedEnvelopeHasOneShape:
    def test_f2c_details_is_always_present(self) -> None:
        response = _typed_envelope(
            ValidationError("bad"), status.HTTP_400_BAD_REQUEST
        )
        assert response.data["error"] == {
            "code": "validation_error",
            "message": "bad",
            "details": {},
        }

    def test_f2d_a_populated_details_rides_through(self) -> None:
        response = _typed_envelope(
            ValidationError("bad", code="x", details={"slot": 3}),
            status.HTTP_400_BAD_REQUEST,
        )
        assert response.data["error"]["details"] == {"slot": 3}

    def test_f2e_the_shape_matches_the_drf_handler(self) -> None:
        """One exception, one envelope — the wrapper and the DRF handler
        agree key-for-key."""
        from common.exceptions import custom_exception_handler

        exc = ValidationError("bad", code="x", details={"a": 1})
        wrapped = _typed_envelope(exc, exc.status_code).data
        handled = custom_exception_handler(exc, {"view": None})
        assert handled is not None and handled.data == wrapped
