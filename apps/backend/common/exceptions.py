"""
Custom exception hierarchy for LedgerSG.

Provides structured error handling and API responses.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from rest_framework import status
from rest_framework.response import Response
from rest_framework.response import Response as DRFResponse  # noqa: E402
from rest_framework.views import exception_handler

if TYPE_CHECKING:
    # P169: the annotation-only symbols (future-annotations at the
    # file head makes the def-site lazy): HttpRequest and Ratelimited
    # never import at runtime — the blocked-path handler keeps its
    # own runtime import of Ratelimited where it isinstance-checks.
    from django.http import HttpRequest
    from django_ratelimit.exceptions import Ratelimited

logger = logging.getLogger(__name__)


class LedgerSGException(Exception):  # noqa: N818 — P61 decision: KEEP the name
    """Base exception for all LedgerSG errors.

    The P61 decision on the registered N818 finding (rename to
    *Error suffix): the name is the project's own public exception
    vocabulary — every API guide example, every `except` clause and
    every test asserts `LedgerSGException` (18 usages). A rename is
    18-file churn with zero behavioral value; the finding is closed
    here, documented, not deferred.
    """

    default_message = "An error occurred"
    default_code = "error"
    # P169: the honest int — the subclasses' status vocabulary spans
    # 400/403/404/409/429/502 (nine overrides); django's constant pins
    # Literal[500] and every override collides. The class-level truth
    # is int (the DRF renderer reads it as one).
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR

    # P82: the constructors are typed — the untyped signature made
    # every `raise LedgerSGException(...)` across the tree an
    # untyped call (the no-untyped-call class, baseline'd in dozens
    # of files). Typing the base types every subclass site at once.
    def __init__(
        self,
        message: str | None = None,
        code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or self.default_message
        self.code = code or self.default_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(LedgerSGException):
    """Business rule validation error."""

    default_message = "Validation failed"
    default_code = "validation_error"
    status_code = status.HTTP_400_BAD_REQUEST


class ImmutabilityError(LedgerSGException):
    """Attempt to modify an immutable record."""

    default_message = "This record cannot be modified"
    default_code = "immutable_record"
    status_code = status.HTTP_409_CONFLICT


class PeppolTransmissionError(LedgerSGException):
    """InvoiceNow transmission failure."""

    default_message = "InvoiceNow transmission failed"
    default_code = "peppol_error"
    status_code = status.HTTP_502_BAD_GATEWAY


class UnauthorizedOrgAccess(LedgerSGException):
    """User attempted to access an organization they don't belong to."""

    default_message = "You do not have access to this organization"
    default_code = "unauthorized_org_access"
    status_code = status.HTTP_403_FORBIDDEN


class PermissionDenied(LedgerSGException):
    """User lacks permission for the requested action."""

    default_message = "Permission denied"
    default_code = "permission_denied"
    status_code = status.HTTP_403_FORBIDDEN


class ResourceNotFound(LedgerSGException):
    """Requested resource does not exist."""

    default_message = "Resource not found"
    default_code = "not_found"
    status_code = status.HTTP_404_NOT_FOUND


class DuplicateResource(LedgerSGException):
    """Attempt to create a resource that already exists."""

    default_message = "Resource already exists"
    default_code = "duplicate_resource"
    status_code = status.HTTP_409_CONFLICT


class RateLimitExceeded(LedgerSGException):
    """Rate limit exceeded for the request."""

    default_message = "Rate limit exceeded. Please try again later."
    default_code = "rate_limit_exceeded"
    status_code = status.HTTP_429_TOO_MANY_REQUESTS


class TaxPointFiledPeriodAckRequired(LedgerSGException):
    """P134 (audit 1's F-01 option (2)): a payment allocation that
    moves a supply's tax point into an already-FILED/AMENDED GST
    period requires the explicit ``acknowledge_filed_period=true``
    acknowledgement — the operator confirms the F7-amendment duty.

    The refusal IS the disclosure: ``details`` carries the same
    filed-period payload the P130 typed warning carries (document_id,
    document_number, tax_point_moved_to, the filed_period dict), so a
    client can render the confirm dialog straight from the 409 body.
    """

    default_message = (
        "This allocation moves the document's tax point into an "
        "already-filed GST period — re-send with acknowledge_filed_period "
        "= true to confirm the amendment-flow (F7) duty."
    )
    default_code = "tax_point_filed_period_ack_required"
    status_code = status.HTTP_409_CONFLICT


class MfaEnrolmentRequired(LedgerSGException):
    """P150/H-01 (audit 2's "single largest residual authentication
    risk"): a PRIVILEGED role-holder (the seven CONTROL flags — the
    approvers/admins doctrine) attempted one of the sensitive seams
    with NO confirmed second factor, and the 14-day enrolment window is
    not open — a phished password must never file GST, move money, or
    grant roles single-factor.

    Deliberately **403, never 401** (the P134 doctrine shared with
    MfaStepUpRequired). The typed envelope is the remedy contract:
    ``details`` carries the scope + the remaining enrolment window when
    one exists — the message itself carries the remedy copy. The LOGIN
    gate's 401 flavour (the P157 org-policy enrolment gate) renders the
    web's enrolment branch; at the SEAM 403 flavour the standard error
    surface carries the refusal's own actionable message (the
    seam-flavour enrolment-prompt rendering is a registered forward
    item — the P174 honest-contract amendment of this docstring).
    """

    default_message = (
        "This account holds a privileged role — enable two-factor "
        "authentication (an authenticator app or a passkey) before "
        "performing this action. The enrolment window may still be "
        "open (see details); past it, the action is refused until a "
        "second factor is confirmed."
    )
    default_code = "mfa_enrolment_required"
    status_code = status.HTTP_403_FORBIDDEN

    def __init__(
        self,
        message: str | None = None,
        code: str | None = None,
        details: dict[str, object] | None = None,
    ) -> None:
        # P175 (N-5): the scope default is the bare-raise backstop
        # only — every raise site passes the seam's own scope (the
        # enrolment refusal carries it in details).
        merged: dict[str, object] = {"scope": "filing"}
        if details:
            merged.update(details)
        super().__init__(message, code, merged)


class MfaStepUpRequired(LedgerSGException):
    """P137/P138 (audit 2's H-02, the second leg): an AUTHENTICATED,
    MFA-enabled actor attempted one of the registered sensitive
    operations without a fresh step-up window — the per-operation
    re-verification the GitHub-sudo pattern names. P194 (audit 2's
    M-08): the census moved to the ONE central sensitivity registry
    (``mfa_service.STEP_UP_SCOPES`` — the statutory family [filing /
    gst_amend / gst_payment / payments], exports, role grants, the MFA
    disarm + its passkey-removal parity, org deactivation, the GST
    registration toggle, the GST-critical settings subset, bank-detail
    changes).

    Deliberately **403, never 401** (the P134 doctrine): the caller is
    authenticated — a 401 would be swallowed by the web api-client's
    refresh flow and bounce the user to /login mid-operation. The
    typed envelope is the retry contract: the refusal body IS the
    disclosure — a client renders the step-up prompt straight from
    ``details`` (the window TTL + the scope), collects a fresh
    authenticator code, POSTs /auth/mfa/step-up/, and re-fires the
    original operation unchanged.
    """

    default_message = (
        "This action needs a fresh two-factor code — verify with an "
        "authenticator code (POST /api/v1/auth/mfa/step-up/) and re-send "
        "the request; the verification window is 5 minutes."
    )
    default_code = "mfa_step_up_required"
    status_code = status.HTTP_403_FORBIDDEN
    # (the ten siblings' own accepted class — the P134 precedent)

    def __init__(
        self,
        message: str | None = None,
        code: str | None = None,
        details: dict[str, object] | None = None,
    ) -> None:
        # the refusal's own disclosure: the caller's scope rides
        # details (the TTL stays the domain constant) — no class-level
        # attr (the instance dict is the only shape). P175 (N-5): the
        # defaults are the BARE-RAISE backstop only — every raise site
        # passes explicit details; the 300 s / "filing" literals are
        # ADR-P172's own doctrine values (a TTL change is a NEW ADR,
        # and the constant lives at mfa_service.MFA_STEP_UP_TTL_SECONDS
        # — keep them in step if that ADR is ever reopened).
        merged: dict[str, object] = {"ttl_seconds": 300, "scope": "filing"}
        if details:
            merged.update(details)
        super().__init__(message, code, merged)


def rate_limit_exceeded_view(
    request: HttpRequest, exception: Ratelimited
) -> DRFResponse:
    """
    Custom view for rate limit exceeded responses.

    Called when django-ratelimit blocks a request.
    Returns a JSON response matching LedgerSG error format.
    """
    from rest_framework.response import Response as DRFResponse

    return DRFResponse(
        {
            "error": {
                "code": "rate_limit_exceeded",
                "message": "Rate limit exceeded. Please try again later.",
                "details": {
                    "retry_after": getattr(exception, "retry_after", 60),
                },
            }
        },
        status=status.HTTP_429_TOO_MANY_REQUESTS,
        headers={"Retry-After": str(getattr(exception, "retry_after", 60))},
    )


def custom_exception_handler(
    exc: Exception, context: dict[str, Any]
) -> DRFResponse | None:
    """
    Custom DRF exception handler for LedgerSG exceptions.

    Converts LedgerSGException instances to standardized API responses.
    Falls back to DRF's default handler for other exceptions.
    """
    # Handle LedgerSG exceptions
    if isinstance(exc, LedgerSGException):
        data = {
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            }
        }
        return Response(data, status=exc.status_code)

    # P11/L-6: the dead ValidationError branch is removed — the only
    # ValidationError imported here IS the LedgerSG subclass of
    # LedgerSGException, so the branch above already handled it; the
    # Django/DRF shapes were never imported and could never reach it.

    # django-ratelimit's blocked requests (block=True decorators) raise
    # Ratelimited — a bare PermissionDenied subclass with no payload. On a
    # DRF view the fallback below would render it as 403 "You do not have
    # permission to perform this action.", which clients cannot distinguish
    # from a real authorization failure (the frontend api-client treats it
    # as an auth failure and bounces to /login). Map it to the documented
    # 429 rate_limit_exceeded contract instead (P10).
    from django_ratelimit.exceptions import Ratelimited

    if isinstance(exc, Ratelimited):
        retry_after = getattr(exc, "retry_after", 60)
        return Response(
            {
                "error": {
                    "code": "rate_limit_exceeded",
                    "message": "Rate limit exceeded. Please try again later.",
                    "details": {"retry_after": retry_after},
                }
            },
            status=status.HTTP_429_TOO_MANY_REQUESTS,
            headers={"Retry-After": str(retry_after)},
        )

    # P193 (report 1's M-1): Django's ObjectDoesNotExist (and its
    # per-model subclasses) rendered as the untyped 500 through the DRF
    # fallback — the live evidence: every unguarded
    # `select_for_update().get(...)` site (document void/approve, the GST
    # generate/file/review family, payments, bank writes, journal writes)
    # answered 500 for well-formed ghost UUIDs while the same ids on GET
    # answered 404. The single-source fix the audit names: map the shape
    # HERE, the 404 `not_found` envelope the guarded services already
    # produce via ResourceNotFound — every service site inherits the
    # mapping without touching one service. Logged at INFO with the model
    # name (the lookup miss is an ordinary client error, never a 5xx
    # monitoring signal).
    from django.core.exceptions import ObjectDoesNotExist

    if isinstance(exc, ObjectDoesNotExist):
        logger.info(
            "lookup miss mapped to 404: %s: %s",
            type(exc).__name__,
            exc,
        )
        return Response(
            {
                "error": {
                    "code": "not_found",
                    "message": "Resource not found",
                    "details": {},
                }
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    # Fall back to DRF's default exception handler
    response = exception_handler(exc, context)

    # If DRF handled it, return as-is
    if response is not None:
        return response

    # Unhandled exception - return generic 500.
    #
    # P13/B-1: DRF's dispatch accepts a Response from this handler, so a
    # plain 500 envelope makes the request look "successful" to Django's
    # ATOMIC_REQUESTS wrapper (and the tenant middleware's request
    # transaction) — partial writes would COMMIT. Marking the transaction
    # for rollback restores the C-04 guarantee one layer up from
    # wrap_response: unexpected exceptions must never leave partial state.
    try:
        from django.db import transaction

        if transaction.get_connection().in_atomic_block:
            transaction.set_rollback(True)
    except Exception as exc:  # noqa: BLE001 — pragma: no cover — no DB connection (e.g. pure unit use); the fallback stays broad so error RENDERING never raises
        logging.getLogger(__name__).debug(
            "set_rollback skipped (no DB connection in scope): %s", exc
        )

    return Response(
        {
            "error": {
                "code": "internal_error",
                "message": "An internal server error occurred",
            }
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
