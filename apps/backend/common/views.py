"""
Common view utilities for LedgerSG.

Response wrappers and view helpers used across all apps.
"""

from collections.abc import Callable
from functools import wraps
from typing import Any

from django.http import HttpResponse
from rest_framework import status
from rest_framework.response import Response

from common.exceptions import (
    DuplicateResource,
    ImmutabilityError,
    LedgerSGException,
    ResourceNotFound,
    ValidationError,
)


def _typed_envelope(exc: LedgerSGException, status_code: int) -> Response:
    """P333 (Wave A1): the ONE typed-envelope builder for the wrapper's
    refusal branches — ``code`` + ``message`` always; ``details`` ONLY
    when the exception carries a non-empty mapping.

    The pre-P333 branches rendered the two-key body and dropped
    ``exc.details`` for every typed refusal: the API guide documents the
    409 ``overlapping_period`` with ``details`` naming the conflicting
    window (``conflicting_return_id`` + the four period members) and the
    400 ``filing_frequency_conflict`` with the org's own value — a client
    rendering the conflict dialog from the body never saw them. A
    details-less refusal (the 404 family) stays byte-identical to the
    two-key shape — no empty ``details`` key is invented."""
    error: dict[str, Any] = {"code": exc.code, "message": exc.message}
    if exc.details:
        error["details"] = exc.details
    return Response({"error": error}, status=status_code)


# P170: the widened honest contract — the audit CSV export view
# returns a plain HttpResponse; DRF Response is its subclass (both
# are the decorator's real traffic).
def wrap_response(func: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
    """
    Decorator that wraps view methods to handle common exceptions
    and standardize response format.

    Handles:
    - ValidationError -> 400 Bad Request
    - ResourceNotFound -> 404 Not Found
    - DuplicateResource -> 409 Conflict
    - ImmutabilityError -> 409 Conflict
    - Generic exceptions -> 500 Internal Server Error

    Usage:
    @wrap_response
    def get(self, request, org_id):
        # Your view logic
        return Response(data)
    """
    import logging

    logger = logging.getLogger(__name__)

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> HttpResponse:
        try:
            return func(*args, **kwargs)
        except ValidationError as e:
            return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
        except ResourceNotFound as e:
            return _typed_envelope(e, status.HTTP_404_NOT_FOUND)
        except DuplicateResource as e:
            return _typed_envelope(e, status.HTTP_409_CONFLICT)
        # P333 (Wave E1): the FILED/AMENDED recompute refusal is an
        # EXPECTED typed refusal, not a server fault — answer it here.
        # Without this branch it fell through to the generic handler
        # below, which logs an ERROR with a traceback for every refused
        # (and correctly refused) request. NOT redundant with the DRF
        # exception handler: this short-circuits before that logging.
        except ImmutabilityError as e:
            return _typed_envelope(e, status.HTTP_409_CONFLICT)
        # Unexpected exceptions MUST propagate.
        #
        # Under ATOMIC_REQUESTS = True, Django wraps the view in a transaction.
        # If we convert an exception into a 500 Response here, Django sees a
        # normal return value and COMMITS the partial multi-step state — the
        # exact failure mode audited as C-04. Re-raising lets the atomic
        # wrapper roll everything back; the server error page / DRF exception
        # handler produces the client-facing 500.
        except Exception:  # noqa: BLE001 — the health probe must answer (its own degradation is the signal, never a 500)
            logger.error(f"View error in {func.__name__}", exc_info=True)
            raise

    return wrapper
