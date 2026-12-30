"""
Common view utilities for LedgerSG.

Response wrappers and view helpers used across all apps.
"""

from collections.abc import Callable
from functools import wraps
from typing import Any

from django.http import HttpResponse
from rest_framework.response import Response

from common.exceptions import LedgerSGException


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
    filing_frequency_conflict with the org's own value — a client
    rendering the conflict dialog from the body never saw them.

    P334/F2: ``details`` is ALWAYS present — the one shape the DRF
    exception handler already emits (an empty refusal carries ``{}``; the
    base class normalises ``None`` to ``{}``). The pre-P334 wrapper
    omitted the key when empty, so one exception had two envelopes
    depending on the path; the P210 403 pins already read the key."""
    error: dict[str, Any] = {
        "code": exc.code,
        "message": exc.message,
        "details": exc.details or {},
    }
    return Response({"error": error}, status=status_code)


# P170: the widened honest contract — the audit CSV export view
# returns a plain HttpResponse; DRF Response is its subclass (both
# are the decorator's real traffic).
def wrap_response(func: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
    """
    Decorator that wraps view methods to handle common exceptions
    and standardize response format.

    Handles:
    - every LedgerSGException subclass -> its own status_code, the ONE
      typed envelope (P334/F2 — the pre-P334 four hand-listed classes
      left PermissionDenied / UnauthorizedOrgAccess / the MFA and
      tax-point refusals to fall to the generic arm's ERROR log)
    - Generic exceptions -> logged + re-raised (the C-04 rollback doctrine)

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
        # P334/F2 (generalising the P333 E1 ImmutabilityError branch):
        # EVERY expected typed refusal answers here with its own status —
        # never through the generic arm's ERROR-with-traceback log below
        # (the pre-P334 four hand-listed classes let every PermissionDenied
        # / UnauthorizedOrgAccess / MFA / tax-point refusal log as a
        # server fault on its way to the DRF handler's identical answer).
        # NOT redundant with that handler: this short-circuits its logging.
        except LedgerSGException as e:
            return _typed_envelope(e, e.status_code)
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
