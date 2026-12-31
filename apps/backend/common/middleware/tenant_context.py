"""
Tenant Context Middleware

THE MOST CRITICAL MIDDLEWARE IN THE SYSTEM.

For EVERY request to an org-scoped URL:
1. Extract org_id from URL path
2. Verify the authenticated user belongs to that org
3. Execute SET LOCAL app.current_org_id = '...' within the atomic transaction
4. Execute SET LOCAL app.current_user_id = '...'
5. Store org_id in contextvars for application-level access

Uses contextvars (NOT threading.local) per Python 3.13+ best practices
for compatibility with async contexts and ASGI.
"""

import contextvars
import logging
import uuid
from collections.abc import Callable
from typing import Any

from django.contrib.auth import get_user_model
from django.db import connection, transaction
from django.db.backends.utils import CursorWrapper
from django.http import HttpRequest, HttpResponse, JsonResponse

from apps.core.models import (
    AppUser,  # noqa: E402 — the concrete model (the P167 narrow-helper precedent)
)

User = get_user_model()

logger = logging.getLogger(__name__)


# Contextvars for application-layer access
_current_org_id: contextvars.ContextVar[uuid.UUID | None] = contextvars.ContextVar(
    "current_org_id", default=None
)


# P144 (audit 1's F-05 deeper half): the READ-ONLY-TRANSACTION doctrine.
# The safe HTTP methods cannot carry write semantics under DRF (a HEAD
# mirrors its GET; OPTIONS is the metadata preflight) — every
# request-spanning transaction this middleware opens for them is
# marked SET TRANSACTION READ ONLY as the transaction's FIRST
# statement: a GET can never write, never take a row lock, and is
# bounded by the P134 role timeouts. Write methods (POST / PUT /
# PATCH / DELETE) keep the read-write shape unchanged. The PDF
# route — the audit's named surface, a GET — is the doctrine's
# exhibit A: reads + the WeasyPrint render inside a provably
# read-only, time-bounded transaction.
_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def get_current_org_id() -> uuid.UUID | None:
    """Get the current organization ID from context."""
    return _current_org_id.get()


class TenantContextMiddleware:
    """
    Middleware that extracts org_id from URL and sets RLS session variables.

    Must be placed AFTER AuthenticationMiddleware in MIDDLEWARE list.
    """

    def _mark_read_only_if_safe(
        self, cursor: CursorWrapper, request: HttpRequest
    ) -> None:
        """P144: mark the transaction READ ONLY for safe methods.

        Must be the FIRST statement inside the atomic block —
        PostgreSQL requires SET TRANSACTION to precede the
        transaction's first query (the live-probe-validated shape;
        SET LOCAL — the RLS GUC pair — still lands inside a
        read-only transaction, and under a nested savepoint the
        read-only attribute scopes to the subtransaction only, so
        the doctrine reproduces faithfully under pytest).
        """
        if request.method in _SAFE_METHODS:
            cursor.execute("SET TRANSACTION READ ONLY")

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        logger.debug(f"TenantContextMiddleware processing: {request.path}")

        # Try to authenticate user if not already authenticated
        user = self._get_authenticated_user(request)
        logger.debug(f"Authenticated user: {user}")

        # Skip for unauthenticated users (let view handle auth)
        # BUT we need to set RLS to NULL to enforce policy denial.
        #
        # C-03: SET LOCAL is transaction-scoped. Under ATOMIC_REQUESTS the
        # request transaction opens strictly INSIDE the view — after this
        # middleware returns. Executing SET LOCAL bare would land in its own
        # autocommit statement and be discarded before any view query.
        # Therefore the request is executed inside a transaction opened HERE,
        # and the same transaction carries the RLS context for every view
        # query. Django's make_view_atomic nests (savepoint) inside it, so
        # commit/rollback semantics are preserved for the whole request.
        if not user or not user.is_authenticated:
            if not self._is_org_scoped(request.path):
                # Non-org-scoped unauthenticated paths (login, register,
                # the health route) carry no context at all — unchanged.
                return self.get_response(request)
            logger.warning(f"No authenticated user for {request.path}, setting RLS to NULL")
            try:
                with transaction.atomic():
                    with connection.cursor() as cursor:
                        self._mark_read_only_if_safe(cursor, request)
                        cursor.execute("SET LOCAL app.current_org_id = ''")
                        cursor.execute("SET LOCAL app.current_user_id = ''")
                        logger.debug("RLS context set to NULL for unauthenticated request")
                    return self.get_response(request)
            except Exception as e:  # noqa: BLE001 — the RLS context must fail LOUD (the raise) whatever the backend error; the log names it first
                logger.error("Failed to set RLS context: %s", e)
                raise

        # Set user on request for downstream use
        request.user = user

        # P95/A04: the user context is set EARLY — before the membership
        # verification, and on EVERY authenticated request (not only the
        # org-scoped ones). The §17 v1.2.6 policies are membership-based:
        # the membership read (the cache miss path) and the org-list
        # route's membership query require app.current_user_id to be set
        # — the pre-P95 NULL-context read-all branch on the tenant-root
        # tables existed precisely because no context was set at these
        # reads, and it read EVERY tenant's organisation, membership and
        # role rows for any session lacking context.
        if not self._is_org_scoped(request.path):
            # Authenticated non-org-scoped request (the orgs list, the
            # organisation creation route): the user context, no org
            # context — the same C-03 transaction doctrine as below.
            with transaction.atomic():
                with connection.cursor() as cursor:
                    self._mark_read_only_if_safe(cursor, request)
                    cursor.execute(
                        "SET LOCAL app.current_user_id = %s",
                        [str(user.id)],
                    )
                return self.get_response(request)

        # Extract org_id from URL
        org_id = self._extract_org_id(request.path)
        logger.debug(f"Extracted org_id: {org_id}")

        if not org_id:
            # No org_id in URL, let view handle it — the user context
            # still applies (set below before the request runs).
            logger.warning(f"No org_id extracted from {request.path}")
            with transaction.atomic():
                with connection.cursor() as cursor:
                    self._mark_read_only_if_safe(cursor, request)
                    cursor.execute(
                        "SET LOCAL app.current_user_id = %s",
                        [str(user.id)],
                    )
                return self.get_response(request)

        # P88/F-E: the token/finally reset — the contextvar MUST restore
        # its pre-request value when the request ends. The bare set()
        # leaked the org id past the request (the executing context is
        # reused for the NEXT request), and TenantModel.save() auto-fills
        # org_id from the contextvar — a tenant row saved with org unset
        # after any org-scoped request inherited the PREVIOUS request's
        # org (a cross-tenant corruption vector; first observed live in
        # the P88 roles-endpoint batch). The token is set only on the
        # verified-success path (the 403 branch never exposes it).
        token = None
        try:
            with transaction.atomic():
                # The user context FIRST — the membership-based §17
                # policies (P95/A04) require it at the membership read
                # below (the cache-miss path queries user_organisation).
                with connection.cursor() as cursor:
                    self._mark_read_only_if_safe(cursor, request)
                    cursor.execute(
                        "SET LOCAL app.current_user_id = %s",
                        [str(user.id)],
                    )

                # Verify user belongs to this org
                if not self._verify_org_membership(user, org_id):
                    logger.warning(f"User {user.id} not authorized for org {org_id}")
                    return JsonResponse(
                        {
                            "error": {
                                "code": "unauthorized_org_access",
                                "message": ("You do not have access to this organization"),
                                "details": {},
                            }
                        },
                        status=403,
                    )

                # P285/C2 (report 5's M-04): a deactivated organisation
                # is unreachable for MUTATIONS. The membership check
                # alone kept every org-scoped write alive on a retired
                # org (the P263 list filter hid it from the LIST only);
                # this seam is the one chokepoint every org-scoped route
                # passes through. Reads stay reachable (the audit trail
                # — the safe methods proceed below unchanged).
                if request.method not in _SAFE_METHODS:
                    from apps.core.models import Organisation

                    if not Organisation.objects.filter(
                        id=org_id, is_active=True
                    ).exists():
                        logger.warning(
                            "P285 mutation refused on inactive org=%s "
                            "user=%s method=%s",
                            org_id,
                            user.id,
                            request.method,
                        )
                        return JsonResponse(
                            {
                                "error": {
                                    "code": "organisation_inactive",
                                    "message": (
                                        "This organisation is deactivated — "
                                        "mutations are refused (reads stay "
                                        "reachable for the audit trail)"
                                    ),
                                    "details": {},
                                }
                            },
                            status=403,
                        )

                # Get user's role for this org
                org_role = self._get_org_role(request.user, org_id)
                logger.debug(f"User role: {org_role}")

                # The org context joins the user context inside the SAME
                # request-spanning transaction (C-03 — see the comment on
                # the unauthenticated branch above).
                with connection.cursor() as cursor:
                    cursor.execute("SET LOCAL app.current_org_id = %s", [str(org_id)])
                    logger.debug(f"RLS context set: org_id={org_id}, user_id={user.id}")

                # Attach to request for view convenience
                token = _current_org_id.set(org_id)
                # P169: the middleware's documented dynamic attrs
                # (the views read request.org_id/org_role). The stub is
                # closed; the Any-typed local is the honest bridge —
                # the plain assignments stay EXACTLY as they were.
                req: Any = request
                req.org_id = org_id
                req.org_role = org_role

                # Proceed with the request INSIDE the same transaction so
                # every view query sees the RLS session variables. Any
                # exception propagates and rolls the whole request back
                # (C-04 discipline: never swallow).
                response = self.get_response(request)

                logger.debug(f"Request completed successfully: {response.status_code}")
                return response
        finally:
            if token is not None:
                _current_org_id.reset(token)

    def _is_org_scoped(self, path: str) -> bool:
        """
        Check if the URL path is org-scoped.

        Org-scoped URLs have the pattern: /api/v1/{org_id}/...
        """
        # Skip non-API paths
        if not path.startswith("/api/v1/"):
            return False

        # Skip auth and non-org paths
        skip_prefixes = [
            "/api/v1/health/",
            "/api/v1/auth/",
            "/api/v1/organisations/",
        ]
        return not any(path.startswith(prefix) for prefix in skip_prefixes)

    def _extract_org_id(self, path: str) -> uuid.UUID | None:
        """
        Extract org_id UUID from URL path.

        URL pattern: /api/v1/{org_id}/...
        """
        try:
            # Remove prefix and split
            parts = path.replace("/api/v1/", "").split("/")
            if not parts:
                return None

            # First part should be the org_id
            org_id_str = parts[0]
            return uuid.UUID(org_id_str)
        except (ValueError, IndexError):
            return None

    def _get_authenticated_user(self, request: HttpRequest) -> AppUser | None:
        """
        Get authenticated user from request.

        First checks request.user (set by Django's AuthenticationMiddleware).
        If not authenticated, tries JWT authentication from Authorization header.

        Returns:
            User instance if authenticated, None otherwise
        """
        # Check if user is already authenticated by Django's middleware
        if hasattr(request, "user") and request.user is not None and request.user.is_authenticated:
            # P232 (Z7 — the session-path cutoff pin): the P231 pin
            # covered the Bearer branch only; the session-authenticated
            # early return rode a revoked lineage untouched. A session
            # predates the revocation-event model (no iat to floor-
            # compare), so the honest consult is the row's OWN stamp:
            # the column's epoch default (NOT NULL DEFAULT
            # '1970-01-01') is the schema's "no event ever" marker —
            # any LATER stamp is a real security event, and the
            # session-authenticated request yields ANONYMOUS
            # (fail-closed: the auth-hash covers password changes
            # only; the other cutoff events left the session riding).
            # The DRF layer still owns the typed 401s — this seam
            # only decides whether the RLS context is set at all.
            revoked_before = getattr(
                request.user, "access_revoked_before", None
            )
            if revoked_before is not None and revoked_before.year > 1970:
                logger.debug(
                    "tenant_context: session-authenticated user=%s "
                    "carries a post-epoch revocation stamp (%s) — "
                    "the security event killed this lineage; "
                    "treating as anonymous",
                    getattr(request.user, "id", None),
                    revoked_before,
                )
                return None
            return request.user

        # Try JWT authentication from Authorization header
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]  # Remove 'Bearer ' prefix
            try:
                from rest_framework_simplejwt.tokens import AccessToken

                access_token = AccessToken(token)
                # P169: the token mapping surfaces Any; the lookup's
                # input coercion is the ORM's own (unchanged). The
                # UUID-typed local is the honest claim — the int()
                # experiment broke the UUID pk lookup: reverted,
                # verified against the RLS suite.
                user_id: uuid.UUID = access_token["user_id"]
                user = AppUser.objects.get(id=user_id)
                # P231 (C2 — the audit's Z3): the cutoff pin. The same
                # floored STRICT-< semantics the project auth class
                # (CORSJWTAuthentication, P229/P230) enforces on every
                # DRF view — the row is ALREADY loaded, the check is a
                # free attribute read. A pre-cutoff token authenticates
                # as NOBODY here (fail-closed ANONYMOUS: no request.user,
                # no RLS GUC — the DRF layer owns the typed 401s; the
                # middleware is a context seam, not an authn surface).
                # The iat coercion is guarded fail-closed inside the
                # predicate (the P230 d1 class: a garbage claim is
                # never a working session).
                from apps.core.services.auth_service import _pre_cutoff

                if user.access_revoked_before is not None and _pre_cutoff(
                    access_token.get("iat"), user.access_revoked_before
                ):
                    logger.debug(
                        "tenant_context: pre-cutoff token (user=%s) — "
                        "the security event killed this session; "
                        "treating as anonymous",
                        user_id,
                    )
                    return None
                return user
            except Exception as exc:  # noqa: BLE001 — any token/user rejection here is the anonymous 401 path (the view's own gate); the debug line makes the reason visible
                # Invalid token - let the view handle it (the 401 path);
                # the debug line makes the rejection reason visible.
                logger.debug("tenant_context: token rejected: %s", exc)

        return None

    def _verify_org_membership(self, user: AppUser, org_id: uuid.UUID) -> bool:
        """
        Verify that the user belongs to the organization.

        Delegates to common.membership_cache (the P85 seam): the cache
        dance + the invalidation surfaces live in ONE library — the
        middleware is a consumer, and future membership-management
        surfaces (revoke / role change / org deactivation) call the
        invalidate trio instead of re-implementing the cache dance.
        """
        # Superadmins can access any org
        if getattr(user, "is_superadmin", False):
            return True

        from common.membership_cache import verify_membership

        try:
            return verify_membership(user.id, org_id)
        except Exception:  # noqa: BLE001 — an unverifiable membership DENIES (fail secure, the RLS posture); the DB errors below decide, never a silent pass
            # If we can't verify, deny access (fail secure)
            return False

    def _get_org_role(self, user: AppUser, org_id: uuid.UUID) -> dict[str, Any] | None:
        """
        Get the user's role for this organization.

        Returns role dict with permission flags.
        """
        try:
            from apps.core.models import UserOrganisation

            user_org = UserOrganisation.objects.select_related("role").get(
                user=user,
                org_id=org_id,
            )

            role = user_org.role
            return {
                "id": role.id,
                "name": role.name,
                "can_manage_org": role.can_manage_org,
                "can_manage_users": role.can_manage_users,
                "can_manage_coa": role.can_manage_coa,
                "can_create_invoices": role.can_create_invoices,
                "can_approve_invoices": role.can_approve_invoices,
                "can_void_invoices": role.can_void_invoices,
                "can_create_journals": role.can_create_journals,
                "can_manage_banking": role.can_manage_banking,
                "can_file_gst": role.can_file_gst,
                "can_view_reports": role.can_view_reports,
                "can_export_data": role.can_export_data,
                # P102/M-03: the PDPA masking flag (the contact serializers'
                # pii_visible decision).
                "can_view_contact_pii": role.can_view_contact_pii,
            }
        except UserOrganisation.DoesNotExist:
            return None
        except Exception:  # noqa: BLE001 — a role fetch failure degrades to no-role (the permission gate denies); never a 500 from the middleware
            return None
