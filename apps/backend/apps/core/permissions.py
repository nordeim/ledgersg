"""
Permission classes for LedgerSG.

DRF permission classes that check user's role within current org.
"""

from rest_framework import permissions
from rest_framework.request import Request
from rest_framework.views import APIView


class IsOrgMember(permissions.BasePermission):
    """
    Permission that checks if user belongs to the org in URL.

    This is enforced by TenantContextMiddleware, but this permission
    provides an extra layer of safety.
    """

    def has_permission(self, request: Request, view: APIView) -> bool:
        # Superadmins can access any org
        if getattr(request.user, "is_superadmin", False):
            return True

        # Check if org_id is set by middleware
        org_id = getattr(request, "org_id", None)
        if not org_id:
            return False

        # Check if user has org_role (set by middleware)
        org_role = getattr(request, "org_role", None)
        return org_role is not None


class HasOrgPermission(permissions.BasePermission):
    """
    Permission that checks if user has a specific permission in the org.

    Usage:
        class MyView(APIView):
            permission_classes = [IsAuthenticated, IsOrgMember, CanCreateInvoices]
    """

    permission_field: str | None = None

    def has_permission(self, request: Request, view: APIView) -> bool:
        # Superadmins have all permissions
        if getattr(request.user, "is_superadmin", False):
            return True

        # Get org_role from request (set by middleware)
        org_role = getattr(request, "org_role", None)
        if not org_role:
            return False

        # Check specific permission
        if self.permission_field:
            # P162 (the typing slice): org_role is the middleware-set
            # role-flag mapping (getattr-typed Any); bool() makes the
            # return's claim explicit — the flag IS a boolean at runtime.
            return bool(org_role.get(self.permission_field, False))

        return True


# Pre-defined permission classes for common operations


class CanManageOrg(HasOrgPermission):
    """Can modify organisation settings."""

    permission_field = "can_manage_org"


class CanCreateInvoices(HasOrgPermission):
    """Can create and edit draft invoices."""

    permission_field = "can_create_invoices"


class CanApproveInvoices(HasOrgPermission):
    """Can approve invoices (creates journal entries)."""

    permission_field = "can_approve_invoices"


class CanVoidInvoices(HasOrgPermission):
    """Can void approved invoices."""

    permission_field = "can_void_invoices"


class CanCreateJournals(HasOrgPermission):
    """Can create manual journal entries."""

    permission_field = "can_create_journals"


class CanManageBanking(HasOrgPermission):
    """Can manage bank accounts and reconciliation."""

    permission_field = "can_manage_banking"


class CanManageUsers(HasOrgPermission):
    """Can invite and manage members (P87 — the membership-management
    surface; the Role model's own flag finally has its consumer)."""

    permission_field = "can_manage_users"


class CanFileGST(HasOrgPermission):
    """Can file GST returns."""

    permission_field = "can_file_gst"


class CanViewReports(HasOrgPermission):
    """Can view financial reports."""

    permission_field = "can_view_reports"


class IsAuthenticatedOrOptions(permissions.BasePermission):
    """
    Allow OPTIONS requests (CORS preflight) without authentication.
    Require authentication for all other methods.

    This is necessary because:
    1. Browser CORS preflight sends OPTIONS without auth tokens
    2. DRF's global IsAuthenticated permission blocks OPTIONS
    3. This allows CORS middleware to respond with headers

    Use this for endpoints that require authentication for all operations
    except CORS preflight checks.
    """

    def has_permission(self, request: Request, view: APIView) -> bool:
        # Allow OPTIONS requests (CORS preflight) without authentication
        if request.method == "OPTIONS":
            return True

        # Require authentication for all other methods
        return bool(request.user and request.user.is_authenticated)
