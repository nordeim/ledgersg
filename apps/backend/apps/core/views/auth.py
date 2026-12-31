"""
Authentication views for LedgerSG.
"""

from typing import cast

from django_ratelimit.decorators import ratelimit
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.core.models import AppUser, Organisation
from apps.core.permissions import IsAuthenticatedOrOptions
from apps.core.serializers.auth import (
    ChangePasswordSerializer,
    LoginSerializer,
    MFAConfirmSerializer,
    MFADeactivateSerializer,
    MFAEnrollSerializer,
    MFAStepUpSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserProfileSerializer,
    VerifyEmailConfirmSerializer,
    VerifyEmailRequestSerializer,
    WebauthnBrowserPayloadSerializer,
    WebauthnLoginBeginSerializer,
    WebauthnPasswordlessBeginSerializer,
    WebauthnRemoveSerializer,
)
from apps.core.services import auth_service
from apps.core.views._refresh_cookie import (
    delete_session_cookies,
    get_refresh_cookie,
    set_session_cookies,
)
from apps.core.views._same_site import refuse_cross_site
from apps.core.views._token_envelope import (
    body_refresh_channel,
    response_with_tokens,
)
from common.exceptions import ValidationError
from common.views import _typed_envelope


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.register_ip", block=True)
def register_view(request: Request) -> Response:
    """
    Register a new user — the calm, enumeration-blind seam (P196,
    audit 1's L-1).

    POST /api/v1/auth/register/
    Rate limit: 5 registrations per hour per IP (settings knob —
    config.ratelimits.register_ip / REGISTER_RATELIMIT_IP; development
    raises the budget for the local e2e suite).

    The response is the SAME 201 calm body whether the address is new
    (the account is created, unverified, the P101 verification email
    mints calmly) or already registered (nothing happens — no account,
    no mutation, no delivery). No tokens are minted here: the login
    ceremony (the password the registrant just chose) is the only
    minting step — the register response carries no ``user``, no
    ``tokens`` and no session cookie (the pre-P196 envelope was the
    register's own oracle: a token pair answered only for a fresh
    address).
    """
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    # The silent decision: None (taken) and AppUser (fresh) BOTH answer
    # the calm body below — the seam never discloses which.
    auth_service.register_user(
        email=serializer.validated_data["email"],
        password=serializer.validated_data["password"],
        full_name=serializer.validated_data["full_name"],
    )

    return Response(
        {
            "message": (
                "Registration received. If this address is new, an account "
                "is ready — verify the link we emailed you, then sign in."
            )
        },
        status=status.HTTP_201_CREATED,
    )


def _emit_auth_audit(user: AppUser, action: str, request: Request) -> None:
    """P11/M-8: emit the curated LOGIN/LOGOUT audit row.

    LOGIN/LOGOUT have been in the event_log CHECK vocabulary since the
    schema shipped but no code ever emitted them. The row carries the
    request context (ip / user agent / path) directly — these are
    org-independent auth events (org_id is the user's default org when
    one exists, NULL for pre-org logins).

    P65/BE-M1: the emission goes through audit.append_event — the
    SECURITY DEFINER writer (schema §19, v1.2.4) that DERIVES the org
    from the acting user's default membership (NULL for the pre-org
    shape). Direct INSERT into audit.event_log is policy-denied for the
    runtime role; the P64 SET LOCAL tenant-context dance is no longer
    needed — the function derives the org itself.
    """
    from apps.core.models import AuditEventLog

    try:
        AuditEventLog.emit(
            user_id=user.id,
            action=action,
            entity_schema="core",
            entity_table="app_user",
            entity_id=user.id,
            new_data={"email": user.email},
            ip_address=request.META.get("REMOTE_ADDR") or None,
            user_agent=(request.META.get("HTTP_USER_AGENT") or "")[:500],
            request_path=request.path[:500],
        )
    except Exception:  # noqa: BLE001 — audit emission must not break the auth flow — but losing the row is a real defect, so log it (the L-04 discipline)
        import logging

        logging.getLogger(__name__).warning(
            "audit emission failed for %s user=%s",
            action,
            user.id,
            exc_info=True,
        )


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.login_ip", block=True)
@ratelimit(key="user_or_ip", rate="config.ratelimits.login_user", block=True)
def login_view(request: Request) -> Response:
    """
    Login user and return JWT tokens.

    POST /api/v1/auth/login/
    Rate limits (settings knobs, P4): LOGIN_RATELIMIT_IP (default 10/min
    per IP; 60/min in the development settings for the e2e budget) and
    LOGIN_RATELIMIT_USER (default 30/min per user_or_ip). Resolved lazily
    per request by django-ratelimit's dotted-path loader.

    P333/C2: a browser-reported ``Sec-Fetch-Site: cross-site`` request
    (a cross-site form POST planting the attacker's session cookie —
    login CSRF) is refused with the typed 403 before anything is
    minted; ``_same_site`` carries the doctrine.
    """
    refusal = refuse_cross_site(request)
    if refusal is not None:
        return refusal

    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        user, tokens = auth_service.login_user(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            totp_code=serializer.validated_data.get("totp_code") or None,
        )

        # P11/M-8: the login event lands in the immutable audit trail.
        _emit_auth_audit(user, "LOGIN", request)

        # P194 (audit 2's H-05): the browser envelope drops the refresh
        # secret from the body (the cookie is the browser channel).
        response = response_with_tokens(
            request,
            {"user": UserProfileSerializer(user).data},
            tokens,
            cookie_setter=set_session_cookies,
        )
        return response

    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_401_UNAUTHORIZED)


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.refresh_ip", block=True)
def refresh_view(request: Request) -> Response:
    """
    Refresh access token.

    POST /api/v1/auth/refresh/
    Rate limit: 20/min per IP (settings knob REFRESH_RATELIMIT_IP —
    P6/E-1; development raises the budget for the local e2e suite).

    Token sources (P4/E-1 + P194/H-05): the request body `refresh` field
    (API clients ONLY — the explicit `X-LedgerSG-API-Client: v1` header,
    the machine channel) OR the HttpOnly `refresh_token` cookie the
    browser replays via credentials:"include" (browser clients —
    cross-reload session persistence; a header-less body refresh falls
    to the cookie). Rotation is identical on both paths: the used token
    is blacklisted; the response sets the new rotated pair (the API
    client's body carries it, the browser's successor lands in the
    cookie — P194/H-05: a browser-shaped body never carries the secret).

    On a failed COOKIE-path refresh the 401 expires both cookies: the
    browser must stop carrying dead session evidence (the JS-side hint
    gate would otherwise keep attempting refreshes against a dead token).
    A failed BODY-path refresh (API clients) sends no Set-Cookie headers.

    P333/C2: a ``Sec-Fetch-Site: cross-site`` request is refused with the
    typed 403 before the cookie is read — the live token is neither
    rotated nor expired (``_same_site`` carries the doctrine).
    """
    refusal = refuse_cross_site(request)
    if refusal is not None:
        return refusal

    # P194 (audit 2's H-05): the body ``refresh`` field is a channel
    # ONLY for the explicit API client — a browser-shaped caller falls
    # to the cookie (the body was never its credential store).
    body_token = request.data.get("refresh") if body_refresh_channel(request) else None
    refresh_token = body_token or get_refresh_cookie(request)

    if not refresh_token:
        return Response(
            {
                "error": {
                    "code": "missing_token",
                    "message": "Refresh token is required",
                    "details": {},
                }
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        tokens = auth_service.refresh_access_token(refresh_token)
        # P194 (audit 2's H-05): the rotated successor renders in the
        # body only for the API client; the browser gets the new cookie.
        response = response_with_tokens(
            request, {}, tokens, cookie_setter=set_session_cookies
        )
        return response

    except ValidationError as e:
        response = _typed_envelope(e, status.HTTP_401_UNAUTHORIZED)
        if not body_token:
            # The cookie was the credential that just failed — expire the
            # dead evidence so the browser drops it (P4/E-1 refinement).
            delete_session_cookies(response)
        return response


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request: Request) -> Response:
    """
    Logout user (blacklist refresh token).

    POST /api/v1/auth/logout/

    Token sources (P4/E-1): body `refresh` field or the HttpOnly refresh
    cookie — whichever is present is blacklisted, and the cookie is expired.
    The presented credential's session lineage is fenced (P251) AND — when
    the caller's access token names a DIFFERENT lineage — that lineage is
    fenced too (P337/L4: a logout never leaves the caller's own session
    alive behind the success body).

    P333/C2: a ``Sec-Fetch-Site: cross-site`` request is refused with the
    typed 403 before anything is blacklisted or expired (``_same_site``
    carries the doctrine).
    """
    refusal = refuse_cross_site(request)
    if refusal is not None:
        return refusal

    # P194 (audit 2's H-05): the body ``refresh`` field is a channel
    # ONLY for the explicit API client (the logout input split — the
    # refresh view's own doctrine).
    refresh_token = (
        request.data.get("refresh") if body_refresh_channel(request) else None
    ) or get_refresh_cookie(request)

    # P165: the DRF user union narrowed once, up front (the _mfa_caller
    # doctrine — IsAuthenticated guarantees a real AppUser past the gate;
    # the two ``revoke_lineage`` writes and the audit row below all take it).
    caller = request.user
    if not isinstance(caller, AppUser):
        raise ValidationError("Authentication required.", code="not_authenticated")

    # P337 (the P336 review's L4): the caller's OWN lineage — the access
    # token's sid — is fenced on the credential branch too. The credential
    # names ITS lineage (``logout_user`` writes that P251 row); a caller
    # presenting another lineage's refresh token (the shared-browser
    # shape: one HttpOnly refresh cookie across two logins) must not leave
    # its own session alive behind "Logged out successfully". The same
    # ``revoke_lineage`` write the no-credential branch lands; a
    # same-lineage logout differs on nothing (the (user, sid) unique key
    # is the idempotency — exactly one fence row).
    from apps.core.services import mfa_service

    caller_sid = mfa_service.actor_sid(request)

    if refresh_token:
        # P295/E1+E2 (the register's standing row): the identity gate —
        # the authenticated caller's id rides the service; a
        # foreign-credential presentation (another user's refresh
        # token) answers the typed ``refresh_not_owned`` 401 (the
        # refresh view's own mapping family), never the RLS 500 the
        # pre-gate fence write answered under the caller's GUC.
        try:
            fenced_sid = auth_service.logout_user(refresh_token, caller_id=caller.pk)
        except ValidationError as e:
            return _typed_envelope(e, status.HTTP_401_UNAUTHORIZED)
        if caller_sid != fenced_sid:
            auth_service.revoke_lineage(caller, sid=caller_sid, reason="LOGOUT")
    else:
        # P336/A3 (the 2026-12-30_4 report's M-02): NO credential
        # presented — the pre-change branch skipped the revocation whole
        # and still answered "Logged out successfully" beside a LOGOUT
        # audit row (nothing had been revoked). The caller's access
        # token names its own lineage: the same P251 fence row lands
        # here, and the success below is true. The branch is total —
        # the authentication class refuses a sid-less access token
        # before this view runs.
        auth_service.revoke_lineage(caller, sid=caller_sid, reason="LOGOUT")

    # P11/M-8: the logout event lands in the immutable audit trail.
    _emit_auth_audit(caller, "LOGOUT", request)

    response = Response({"message": "Logged out successfully"})
    delete_session_cookies(response)
    return response


def _authenticated_user(request: Request) -> AppUser:
    """P170: the DRF user union narrowed once — me_view sits behind
    IsAuthenticatedOrOptions (GET/PATCH refuse anonymous at the gate;
    the OPTIONS arm returns before this is reachable)."""
    if isinstance(request.user, AppUser):
        return request.user
    raise NotAuthenticated("Authentication required.")


@api_view(["GET", "PATCH", "OPTIONS"])  # Added OPTIONS for CORS preflight
@permission_classes([IsAuthenticatedOrOptions])  # Allow OPTIONS without auth
def me_view(request: Request) -> Response:
    """
    Get or update current user profile.

    GET /api/v1/auth/me/
    PATCH /api/v1/auth/me/
    OPTIONS /api/v1/auth/me/  # CORS preflight
    """
    # Handle OPTIONS preflight request
    if request.method == "OPTIONS":
        return Response(status=200)

    if request.method == "GET":
        return Response(UserProfileSerializer(_authenticated_user(request)).data)

    # PATCH - update profile
    serializer = UserProfileSerializer(
        _authenticated_user(request), data=request.data, partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="user_or_ip", rate="config.ratelimits.change_password_user", block=True)
def change_password_view(request: Request) -> Response:
    """
    Change user password.

    POST /api/v1/auth/change-password/

    P145 (audit 1's M-03): the view-level rate limit — the last
    credential-bearing seam without one (the wrong-old-password
    guessing surface is bounded by both this budget and the shared
    P101 lockout verifier now riding the old-password verdict).
    """
    serializer = ChangePasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    # P165: the DRF user union narrowed per the _mfa_caller doctrine
    # (IsAuthenticated guarantees a real AppUser past the gate).
    caller = request.user
    if not isinstance(caller, AppUser):
        raise ValidationError("Authentication required.", code="not_authenticated")

    try:
        from apps.core.services import mfa_service

        # P336/A4: the re-auth lane is the caller's own lineage
        auth_service.change_password(
            user=caller,
            old_password=serializer.validated_data["old_password"],
            new_password=serializer.validated_data["new_password"],
            sid=mfa_service.actor_sid(request),
        )

        # Every outstanding refresh token was revoked server-side — the
        # browser's refresh cookie (and the session_hint evidence marker)
        # must die with them (P4/E-1).
        response = Response({"message": "Password changed successfully"})
        delete_session_cookies(response)
        return response

    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_organisations_view(request: Request) -> Response:
    """
    Get current user's organisations.

    GET /api/v1/auth/organisations/
    """
    caller = request.user
    if not isinstance(caller, AppUser):
        raise ValidationError("Authentication required.", code="not_authenticated")
    memberships = auth_service.get_user_organisations(caller)

    data = []
    for membership in memberships:
        data.append(
            {
                "id": str(membership.id),  # Membership ID
                "org": {
                    "id": str(membership.org.id),
                    "name": membership.org.name,
                    "legal_name": membership.org.legal_name,
                    "uen": membership.org.uen,
                    "entity_type": membership.org.entity_type,
                    "gst_registered": membership.org.gst_registered,
                    "gst_reg_number": membership.org.gst_reg_number,
                    "gst_reg_date": membership.org.gst_reg_date,
                    "gst_scheme": membership.org.gst_scheme,
                    "gst_filing_frequency": membership.org.gst_filing_frequency,
                    "peppol_participant_id": membership.org.peppol_participant_id,
                    "invoicenow_enabled": membership.org.invoicenow_enabled,
                    "fy_start_month": membership.org.fy_start_month,
                    "base_currency": membership.org.base_currency,
                    "timezone": membership.org.timezone,
                    "is_active": membership.org.is_active,
                },
                "role": {
                    "id": str(membership.role.id),
                    "name": membership.role.name,
                    "can_manage_org": membership.role.can_manage_org,
                    "can_manage_users": membership.role.can_manage_users,
                    "can_manage_coa": membership.role.can_manage_coa,
                    "can_create_invoices": membership.role.can_create_invoices,
                    "can_approve_invoices": membership.role.can_approve_invoices,
                    "can_void_invoices": membership.role.can_void_invoices,
                    "can_create_journals": membership.role.can_create_journals,
                    "can_manage_banking": membership.role.can_manage_banking,
                    "can_file_gst": membership.role.can_file_gst,
                    "can_view_reports": membership.role.can_view_reports,
                    "can_export_data": membership.role.can_export_data,
                    # P102/M-03: the PDPA masking flag (the contact
                    # serializers' pii_visible decision).
                    "can_view_contact_pii": membership.role.can_view_contact_pii,
                },
                "is_default": membership.is_default,
            }
        )

    # P21/BE-M6: the list-envelope unification — the raw array becomes
    # {results, count} like every other list surface (the frontend's
    # org-selector + the bootstrap script read one key).
    return Response({"results": data, "count": len(data)})


# P288/B2: the promote's 0-row sentinel — the membership vanished
# between the view's unlocked fetch and the write (the revocation
# race); the raise unwinds the savepoint so the demotions roll back
# with the failed flip, and the view answers the typed 409.
class _MembershipRevokedMidRequestError(Exception):
    """The set-default-org promote found no row to update."""


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def set_default_org_view(request: Request) -> Response:
    """
    Set user's default organisation.

    POST /api/v1/auth/set-default-org/
    Body: { "org_id": "uuid" }
    """
    from apps.core.models import UserOrganisation

    org_id = request.data.get("org_id")
    if not org_id:
        return Response(
            {
                "error": {
                    "code": "missing_org_id",
                    "message": "org_id is required",
                    "details": {},
                }
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    # P165: the DRF user union narrowed per the _mfa_caller doctrine
    # (IsAuthenticated guarantees a real AppUser past the gate).
    caller = request.user
    if not isinstance(caller, AppUser):
        raise ValidationError("Authentication required.", code="not_authenticated")

    # Verify user belongs to this org
    try:
        user_org = UserOrganisation.objects.get(
            user=caller, org_id=org_id, accepted_at__isnull=False
        )
    except UserOrganisation.DoesNotExist:
        return Response(
            {
                "error": {
                    "code": "unauthorized",
                    "details": {},
                    "message": "You do not have access to this organisation",
                }
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    # P286/A2a (report 5's L-arm tail + the C2 chokepoint's last
    # bypass): an INACTIVE organisation can never become the default —
    # the default is the audit-attribution org (the token claim, the
    # append_event derivation); the C2 middleware seam refuses
    # org-scoped mutations on inactive orgs, and this non-org-scoped
    # route refuses the one mutation it owns. The read rides the
    # membership arm of rls_select_organisation (the middleware set
    # app.current_user_id before the view).
    # P287/B8 (the self-audit's I-4): the copy covers BOTH truths —
    # the org may be deactivated OR invisible to this account (the
    # defensive RLS branch; the membership resolved but the org row
    # read as absent) — never the misleading deactivated-only story.
    target_org = Organisation.objects.filter(id=org_id).first()
    if target_org is None or not target_org.is_active:
        return Response(
            {
                "error": {
                    "code": "organisation_inactive",
                    "details": {},
                    "message": (
                        "This organisation is deactivated or not "
                        "visible to your account, and cannot be set "
                        "as the default"
                    ),
                }
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    # P286/A2b (the serving-role flip): this route is NOT org-scoped,
    # so the middleware sets only app.current_user_id — the org-scoped
    # rls_update_user_organisation policy would no-op BOTH the
    # demotion and the promotion under the serving role (the
    # pre-P286 shape's bulk .update() silently cleared nothing, and
    # the promotion save rode whatever ambient org context happened
    # to be on the connection). The demotion loop's own precedent:
    # each row's UPDATE rides that row's org context, transaction-
    # local and re-settable per row (the _assign_owner_role shape).
    # P287/B5 (the self-audit's L-4, §3 decision 9): the write
    # section rides its own savepoint and reads in deterministic pk
    # order — two concurrent flips take the row locks in the SAME
    # order (the deadlock-free shape), and the v1.2.98 one-default
    # partial unique index's IntegrityError (the promote that loses
    # the race) surfaces as the typed 409, never an untyped 500 (the
    # savepoint rolls the partial demotions back; the winner's flip
    # stands — the index is the guard, the failure mode is the fix).
    from django.db import IntegrityError, connection, transaction

    try:
        with transaction.atomic():
            current_defaults = list(
                UserOrganisation.objects.filter(
                    user=caller, is_default=True
                )
                .exclude(pk=user_org.pk)
                .select_related("org")
                .order_by("pk")
            )
            for membership in current_defaults:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT set_config('app.current_org_id', %s, true)",
                        [str(membership.org_id)],
                    )
                membership.is_default = False
                membership.save(update_fields=["is_default", "updated_at"])

            # Set new default (under the target org's own context)
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT set_config('app.current_org_id', %s, true)",
                    [str(user_org.org_id)],
                )
            # P288/B2 (the P287 self-audit's SB-L2): the promote is
            # ROWCOUNT-AWARE. The membership was fetched UNLOCKED
            # (deliberate — the P287 §3 decision 9 posture:
            # select_for_update would apply the org-scoped UPDATE
            # policy's USING on this non-org-scoped route and
            # silently empty the lock set), so a revocation landing
            # between the fetch and this write makes the write a
            # 0-ROW update — Django's save() never raises on it, and
            # the pre-P288 view answered a phantom 200 "Default
            # organisation updated" having written NOTHING. The
            # DB-level audit trigger fires identically on the
            # queryset path (it rides the table, not the ORM).
            from django.utils import timezone as dj_tz

            promoted = UserOrganisation.objects.filter(
                pk=user_org.pk
            ).update(is_default=True, updated_at=dj_tz.now())
            if not promoted:
                # the membership vanished mid-request: roll the
                # demotions back with it (the raise unwinds the
                # savepoint) and answer the typed 409 — the prior
                # default STANDS
                raise _MembershipRevokedMidRequestError()
    except _MembershipRevokedMidRequestError:
        return Response(
            {
                "error": {
                    "code": "membership_revoked_midrequest",
                    "details": {},
                    "message": (
                        "This organisation membership was revoked "
                        "while the request was in flight — refresh "
                        "and retry"
                    ),
                }
            },
            status=status.HTTP_409_CONFLICT,
        )
    except IntegrityError:
        return Response(
            {
                "error": {
                    "code": "default_org_flip_conflict",
                    "details": {},
                    "message": (
                        "Another default-organisation change just "
                        "landed for this account — retry the request"
                    ),
                }
            },
            status=status.HTTP_409_CONFLICT,
        )

    return Response(
        {
            "message": "Default organisation updated",
            "default_org": {
                "id": str(user_org.org.id),
                "name": user_org.org.name,
            },
        }
    )


# ═══════════════════════════════════════════════════════════════════════════
# P101/A14 — the account-security surfaces (AllowAny, the auth namespace)
# ═══════════════════════════════════════════════════════════════════════════


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.password_reset_ip", block=True)
def password_reset_request_view(request: Request) -> Response:
    """Request a password reset (the always-calm surface).

    POST /api/v1/auth/password-reset/  {"email": "user@example.com"}

    The response is the SAME 200 whether or not the email is registered
    (no user enumeration): a registered, active user gets the single-use
    30-minute token by email — the raw token is delivered by email ONLY,
    never in any API payload. A fresh request revokes the outstanding
    predecessor (one live token per user).

    Rate limit: 5/hour per IP (settings knob
    PASSWORD_RESET_RATELIMIT_IP — the anti email-flood budget;
    development raises it for the local e2e suite).
    """
    serializer = PasswordResetRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    auth_service.request_password_reset(serializer.validated_data["email"])

    return Response(
        {"message": ("If that email is registered, a password reset link has been sent")}
    )


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.password_reset_confirm_ip", block=True)
def password_reset_confirm_view(request: Request) -> Response:
    """Confirm a password reset (the single-use token surface).

    POST /api/v1/auth/password-reset/confirm/  {"token": "...", "new_password": "..."}

    The token is single-use and expires 30 minutes after its request; a
    replay is refused with the typed ``token_used`` error. A successful
    confirm changes the password, stamps ``password_changed_at``, revokes
    EVERY outstanding refresh token (the H-05 doctrine — a reset after
    suspected compromise leaves no attacker session alive), clears any
    account lockout, and lands the ``PASSWORD_RESET`` audit row.

    Rate limit: 10/hour per IP (PASSWORD_RESET_CONFIRM_RATELIMIT_IP — the
    brute-force budget on a 256-bit token; defense in depth).
    """
    serializer = PasswordResetConfirmSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        user = auth_service.confirm_password_reset(
            token=serializer.validated_data["token"],
            new_password=serializer.validated_data["new_password"],
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)

    return Response(
        {
            "message": "Password reset successfully",
            "email": user.email,
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.verify_email_ip", block=True)
def verify_email_request_view(request: Request) -> Response:
    """(Re)send the email-verification link (the always-calm surface).

    POST /api/v1/auth/verify-email/  {"email": "user@example.com"}

    The response is the SAME 200 whether or not the email is registered
    (and whether the user is already verified — nothing is delivered for
    a verified user or a stranger). A registered, active, UNVERIFIED
    user gets the single-use 24-hour token by email.

    Rate limit: 5/hour per IP (VERIFY_EMAIL_RATELIMIT_IP).
    """
    serializer = VerifyEmailRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    auth_service.request_email_verification(serializer.validated_data["email"])

    return Response(
        {
            "message": (
                "If that email is registered and unverified, a verification link has been sent"
            )
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.verify_email_ip", block=True)
def verify_email_confirm_view(request: Request) -> Response:
    """Confirm an email verification (the single-use token surface).

    POST /api/v1/auth/verify-email/confirm/  {"token": "..."}

    The token is single-use and expires 24 hours after its request. A
    successful confirm stamps ``email_verified_at`` (the soft-flag
    contract: login is unchanged and, since P196, the calm register
    mints no tokens at all — the flag surfaces on every user object)
    and lands the ``EMAIL_VERIFIED`` audit row.

    Rate limit: 5/hour per IP (VERIFY_EMAIL_RATELIMIT_IP — shared with
    the request surface; the confirm is the rarer leg).
    """
    serializer = VerifyEmailConfirmSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        user = auth_service.confirm_email_verification(
            token=serializer.validated_data["token"],
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)

    return Response(
        {
            "message": "Email verified successfully",
            "email": user.email,
        }
    )


# ═══════════════════════════════════════════════════════════════════════════
# P105/C — the user-session read surface (the "where am I signed in" console)
# ═══════════════════════════════════════════════════════════════════════════


def _cookie_jti(request: Request) -> str | None:
    """The caller's live refresh cookie's jti, if a live one rode the request.

    The refresh cookie travels on ``/api/v1/auth/`` paths (the cookie's
    own path contract), so the sessions surface — same namespace —
    receives it. A dead/expired/blacklisted cookie marks nothing: the
    current-session marker is display-only, and a failed verification
    is not an error for this read.
    """
    from rest_framework_simplejwt.tokens import RefreshToken, Token

    raw = get_refresh_cookie(request)
    if not raw:
        return None
    try:
        # simplejwt's own annotation gap (P165): the runtime decode()
        # takes the encoded str; __init__ is annotated Optional[Token];
        # __getitem__ is Any-typed, so the claim read gets a typed local.
        jti = str(RefreshToken(cast("Token", raw))["jti"])
        return jti
    except Exception:  # noqa: BLE001 — the marker is best-effort by design
        return None


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def sessions_list_view(request: Request) -> Response:
    """The caller's active sessions (the account-security console).

    GET /api/v1/auth/sessions/

    The outstanding refresh tokens of the CALLER (never another
    user's — the listing is user-scoped by construction), only the
    not-yet-blacklisted rows, with ``is_current`` marking the row
    whose jti equals the caller's live refresh cookie.
    """
    caller = request.user
    if not isinstance(caller, AppUser):
        raise ValidationError("Authentication required.", code="not_authenticated")
    sessions = auth_service.list_sessions(caller, current_jti=_cookie_jti(request))
    return Response({"results": sessions, "count": len(sessions)})


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def session_revoke_view(request: Request, jti: str) -> Response:
    """Sign out ONE other session (the stale-device console).

    DELETE /api/v1/auth/sessions/{jti}/

    The typed guards (the service seam): ``session_not_found`` (404 —
    a jti that is not one of the caller's own outstanding rows; the
    revoke is user-scoped by construction) and
    ``current_session_refused`` (400 — the jti IS the caller's live
    refresh cookie; the logout endpoint owns that flow).
    """
    caller = request.user
    if not isinstance(caller, AppUser):
        raise ValidationError("Authentication required.", code="not_authenticated")
    auth_service.revoke_session(caller, jti, current_jti=_cookie_jti(request))
    return Response({"message": "Session signed out", "jti": jti})


# ═══════════════════════════════════════════════════════════════════════════
# P136/H-02 — the MFA/TOTP surfaces (authenticated: the second factor is
# the login endpoint's rider, not a new unauthenticated surface)
# ═══════════════════════════════════════════════════════════════════════════


def _mfa_caller(request: Request) -> AppUser:
    """Narrow the DRF user union for the typed MFA service seams (the
    members.py P133 pattern, centralized): ``IsAuthenticated`` guarantees
    a real ``AppUser`` past the permission gate; a misrouted call (the
    view mounted without its permission pair) refuses fail-closed."""
    user = request.user
    if not isinstance(user, AppUser):
        raise ValidationError("Authentication required.", code="not_authenticated")
    return user


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="ip", rate="config.ratelimits.mfa_enroll_ip", method="POST", block=True)
@ratelimit(key="user_or_ip", rate="config.ratelimits.mfa_enroll_user", method="POST", block=True)
def mfa_view(request: Request) -> Response:
    """The caller's MFA status (GET) or a fresh enrollment (POST).

    GET /api/v1/auth/mfa/  → {"enabled": bool, "pending": bool,
                              "recovery_codes_remaining": int} (P334/D3)
    POST /api/v1/auth/mfa/ → {"secret": "<base32>", "provisioning_uri": "otpauth://..."}

    The POST starts a PENDING device row (any pending predecessor is
    revoked); the raw secret + the provisioning URI are shown ONCE in
    this response and never again — the stored row carries the
    Fernet-sealed envelope only. An already-ENABLED user is refused
    typed (deactivate first — MFA is never silently replaced).
    """
    from apps.core.services import mfa_service

    if request.method == "GET":
        return Response(mfa_service.status(_mfa_caller(request)))

    # P147 (F-02): the enroll re-auth — the password rides the POST body
    serializer = MFAEnrollSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        # P336/A1: the caller's lineage rides the factor_add gate
        payload = mfa_service.begin_enrollment(
            _mfa_caller(request),
            serializer.validated_data["password"],
            sid=mfa_service.actor_sid(request),
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response(payload)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="user_or_ip", rate="config.ratelimits.mfa_confirm_user", block=True)
def mfa_confirm_view(request: Request) -> Response:
    """Activate the pending enrollment with a current authenticator code.

    POST /api/v1/auth/mfa/confirm/  {"code": "123456"}

    A successful confirm marks the device confirmed, mints the 8
    single-use recovery codes — shown ONCE in this response and never
    again (sha256 hashes are what persist) — and lands the MFA_ENABLED
    audit row. A wrong code is the typed ``invalid_totp_code``.
    """
    from apps.core.services import mfa_service

    serializer = MFAConfirmSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        # P336/A1: the confirm re-checks the factor_add window on the
        # same lineage the begin was opened for
        payload = mfa_service.confirm_enrollment(
            _mfa_caller(request),
            serializer.validated_data["code"],
            serializer.validated_data["password"],
            sid=mfa_service.actor_sid(request),
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response(payload)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="user_or_ip", rate="config.ratelimits.mfa_deactivate_user", block=True)
def mfa_deactivate_view(request: Request) -> Response:
    """Turn MFA off — the password re-auth required.

    POST /api/v1/auth/mfa/deactivate/  {"password": "..."}

    The password re-auth (typed ``invalid_credentials`` on a mismatch —
    a stolen access token alone cannot strip the factor); the device is
    revoked, the recovery set dies with it, and the MFA_DISABLED audit
    row lands.

    P190 (audit 1's AUD-08): the seam joins the step-up-gated family —
    a factor-holding caller also needs a fresh window, and the view
    threads the caller's OWN session lineage (the verified token's sid
    claim) so the window binds to this caller (the P149 doctrine). A
    window-less call answers the typed 403 ``mfa_step_up_required``
    (the envelope's details carry the scope ``mfa_deactivate`` + the
    TTL + the factor) — the same family every sensitive seam answers;
    the client renders the step-up ceremony on it and re-fires.
    """
    from apps.core.services import mfa_service

    serializer = MFADeactivateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        mfa_service.deactivate(
            _mfa_caller(request),
            serializer.validated_data["password"],
            sid=mfa_service.actor_sid(request),
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response(
        {"message": "Multi-factor authentication disabled"}
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="user_or_ip", rate="config.ratelimits.mfa_stepup_user", block=True)
def mfa_step_up_view(request: Request) -> Response:  # the login_view sibling's own accepted class
    """Open the per-operation re-verification window (P137/H-02 — the
    second leg).

    POST /api/v1/auth/mfa/step-up/  {"totp_code": "123456"}
    → 200 {"step_up_expires_at": "<iso>"}

    A fresh authenticator code stamps the 5-minute window on the
    caller's device row — every sensitive seam (filing / payments /
    gst_payment / exports / role grants) within the window proceeds. The typed
    refusals ride the P136 trio's pattern: ``mfa_not_enabled`` (no
    confirmed device — you cannot step up without the factor),
    ``invalid_totp`` (a wrong/spent code; the shared device counter
    increments), ``mfa_locked`` (the device-scoped lockout).

    Rate limits (the one NEW surface gated at birth): the
    MFA_STEPUP_RATELIMIT_USER knob (default 5/min per user_or_ip;
    raised in the development settings for the local e2e budget).
    """
    from apps.core.services import mfa_service

    serializer = MFAStepUpSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        payload = mfa_service.step_up(
            _mfa_caller(request),
            serializer.validated_data["totp_code"],
            sid=mfa_service.actor_sid(request),
            # P202 (report 7's R5-I2): the ceremony's own scope rides
            # the stamp — the client threads the 403's disclosure so
            # the two crown jewels (filing/role_grants) get a window
            # stamped for themselves.
            scope=serializer.validated_data.get("scope"),
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response(payload)

# ═══════════════════════════════════════════════════════════════════════════
# P139/H-02 — the WebAuthn/passkey surfaces (the browser-credential
# second factor: the register/assertion pairs + the management list)
# ═══════════════════════════════════════════════════════════════════════════


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def webauthn_list_view(request: Request) -> Response:
    """The caller's live passkeys (the settings card's list).

    GET /api/v1/auth/webauthn/  → {"credentials": [...]}
    """
    from apps.core.services import webauthn_service

    try:
        return Response(
            {"credentials": webauthn_service.list_credentials(_mfa_caller(request))}
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="ip", rate="config.ratelimits.webauthn_register_ip", block=True)
@ratelimit(key="user_or_ip", rate="config.ratelimits.webauthn_register_user", block=True)
def webauthn_register_begin_view(request: Request) -> Response:
    """Start a passkey enrollment: the options JSON for
    ``navigator.credentials.create`` (the RP id + the fresh sealed
    challenge — the row is kind='registration').

    POST /api/v1/auth/webauthn/register/begin/  {}
    → 200 {"public_key": {…the options…}}
    """
    from apps.core.services import webauthn_service

    # P147 (F-02): the register re-auth — the password rides the POST
    # body; the service's verifier refuses the blank/wrong password
    # with the typed invalid_credentials envelope
    try:
        from apps.core.services import mfa_service

        payload = webauthn_service.begin_registration(
            _mfa_caller(request),
            str(request.data.get("password") or ""),
            # P336/A1: the ``factor_add`` window is sid-bound like every
            # other scope — the lineage id rides the access token.
            sid=mfa_service.actor_sid(request),
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response(payload)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="ip", rate="config.ratelimits.webauthn_register_ip", block=True)
@ratelimit(key="user_or_ip", rate="config.ratelimits.webauthn_register_user", block=True)
def webauthn_register_finish_view(request: Request) -> Response:
    """Finish the enrollment: the browser's attestation payload verified
    against the row's challenge → the credential row + the
    MFA_PASSKEY_ADDED audit row.

    POST /api/v1/auth/webauthn/register/finish/
      {id, rawId, type, response: {clientDataJSON, attestationObject, …}}
    → 200 {"credential": {"id": …}}
    """
    from apps.core.services import webauthn_service

    # P147 (F-02): the finish re-auth — the password rides ALONGSIDE
    # the credential payload (popped before the browser-payload
    # validation; the attestation shape itself is unchanged)
    data = dict(request.data) if isinstance(request.data, dict) else {}
    password = str(data.pop("password", "") or "")
    serializer = WebauthnBrowserPayloadSerializer(data=data)
    serializer.is_valid(raise_exception=True)
    try:
        from apps.core.services import mfa_service

        payload = webauthn_service.finish_registration(
            _mfa_caller(request),
            serializer.validated_data,
            password,
            sid=mfa_service.actor_sid(request),
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response(payload)


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.webauthn_login_ip", block=True)
@ratelimit(key="user_or_ip", rate="config.ratelimits.webauthn_login_user", block=True)
def webauthn_login_begin_view(request: Request) -> Response:
    """The login-path challenge mint (the password verdict FIRST —
    the P136 login-gate placement: never an oracle) → the assertion
    options JSON (the user's live credentials as the allow-list).

    POST /api/v1/auth/webauthn/login/begin/  {"email", "password"}
    → 200 {"public_key": {…the options…}}
    → 401 {"error": {"code": "invalid_credentials", …}}

    Rate limits (the login pair's own posture, the P4 doctrine):
    WEBAUTHN_RATELIMIT_IP / WEBAUTHN_RATELIMIT_USER (the knobs).
    """
    from apps.core.services import webauthn_service

    serializer = WebauthnLoginBeginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        payload = webauthn_service.begin_login(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
    except ValidationError as e:
        # P142: the gate family's typed refusals ride the 401 family —
        # account_locked / password_reset_required are login refusals
        # (the login_view's own mapping), the ceremony errors stay 400
        code_status = (
            status.HTTP_401_UNAUTHORIZED
            if e.code
            in ("invalid_credentials", "account_locked", "password_reset_required")
            else status.HTTP_400_BAD_REQUEST
        )
        return _typed_envelope(e, code_status)
    return Response(payload)


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.webauthn_login_ip", block=True)
@ratelimit(key="user_or_ip", rate="config.ratelimits.webauthn_login_user", block=True)
def webauthn_passwordless_begin_view(request: Request) -> Response:
    """P142 (the register's head) — the passkey PASSWORDLESS login's
    begin: the email identifies, the passkey's possession proof
    authenticates, the password is never involved.

    POST /api/v1/auth/webauthn/passwordless/begin/  {"email"}
    → 200 {"public_key": {…the options…}}  (the REAL begin for a
    passkey holder; the SYNTHESIZED no-enumeration decoy — identical
    shape, no challenge row minted — for unknown emails, inactive
    accounts, and passkey-less users)
    → 401 {"error": {"code": "account_locked" | "password_reset_required"}}

    The finish reuses POST /api/v1/auth/webauthn/assertion/finish/ —
    the challenge row's ``kind="passwordless"`` branch mints the JWT
    pair (the login_view's own response shape) and fires the breach
    screen rider.

    Rate limits (the login family's own pair — no new knobs):
    WEBAUTHN_RATELIMIT_IP / WEBAUTHN_RATELIMIT_USER.
    """
    from apps.core.services import webauthn_service

    serializer = WebauthnPasswordlessBeginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        payload = webauthn_service.begin_passwordless(
            email=serializer.validated_data["email"],
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_401_UNAUTHORIZED)
    return Response(payload)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="user_or_ip", rate="config.ratelimits.webauthn_login_user", block=True)
def webauthn_assertion_begin_view(request: Request) -> Response:
    """The authenticated step-up challenge mint (the passkey's own
    window opener — the P137 window via the second factor): the
    assertion options JSON for ``navigator.credentials.get``.

    POST /api/v1/auth/webauthn/assertion/begin/  {}
    → 200 {"public_key": {…the options…}}
    """
    from apps.core.services import webauthn_service

    try:
        payload = webauthn_service.begin_step_up(_mfa_caller(request))
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response(payload)


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="config.ratelimits.webauthn_login_ip", block=True)
@ratelimit(key="user_or_ip", rate="config.ratelimits.webauthn_login_user", block=True)
def webauthn_assertion_finish_view(request: Request) -> Response:
    """Finish the assertion — the challenge row's KIND decides the
    branch:

    - ``login`` → the JWT pair + the session cookies (the login_view's
      own response shape — the password verdict already happened at
      the begin; the possession proof completes the two factors).
    - ``step_up`` → the per-operation window opened (the user-level
      stamp; the response carries ``step_up_expires_at``).

    POST /api/v1/auth/webauthn/assertion/finish/
      {id, rawId, type, response: {clientDataJSON, authenticatorData,
                                  signature, userHandle}}
    """
    from apps.core.services import mfa_service, webauthn_service

    # P334/C1: the fourth cookie-minting site joins the P333 C2 guard —
    # a browser-reported ``Sec-Fetch-Site: cross-site`` request is
    # refused with the typed 403 before the payload is read, so the
    # login branch's ``set_session_cookies`` can never be driven by a
    # cross-site page (``_same_site`` carries the doctrine).
    refusal = refuse_cross_site(request)
    if refusal is not None:
        return refusal

    serializer = WebauthnBrowserPayloadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    # P202 (report 7's R5-I2): the optional scope rides BESIDE the
    # browser payload (the client threads the 403's own disclosure) —
    # popped here, validated against the gate's registry, and passed
    # to the finish so the step_up arm stamps the lineage TRIPLE.
    # A bogus scope answers the typed invalid_step_up_scope 400.
    payload = dict(serializer.validated_data)
    scope = payload.pop("scope", None)
    if isinstance(scope, str):
        scope = scope.strip() or None
    if scope is not None and scope not in mfa_service.STEP_UP_SCOPES:
        return Response(
            {
                "error": {
                    "code": "invalid_step_up_scope",
                    "details": {},
                    "message": (
                        "Unknown step-up scope — the ceremony can only be "
                        "opened for a scope the gate itself registered."
                    ),
                }
            },
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        # P336/A9: the request context rides the LOGIN audit row
        payload = webauthn_service.finish_assertion(
            payload,
            sid=mfa_service.actor_sid(request),
            scope=scope,
            request_context={
                "ip_address": request.META.get("REMOTE_ADDR") or None,
                "user_agent": (request.META.get("HTTP_USER_AGENT") or "")[:500],
                "request_path": request.path[:500],
            },
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)

    if "tokens" in payload:
        # the login branch — the login_view's own response + cookies.
        # The typed shapes the service's dict[str, object] hides:
        # P194 (audit 2's H-05): the browser envelope drops the refresh
        # secret (the cookie is the browser channel); the API-client
        # header keeps the full body pair.
        tokens = cast("dict[str, str]", payload["tokens"])
        response = response_with_tokens(
            request,
            {
                "user": UserProfileSerializer(
                    cast("AppUser", payload["user"])
                ).data
            },
            tokens,
            cookie_setter=set_session_cookies,
        )
        return response
    return Response(payload)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
@ratelimit(key="user_or_ip", rate="config.ratelimits.webauthn_remove_user", block=True)
def webauthn_remove_view(request: Request, credential_id: str) -> Response:
    """Remove a passkey (the password re-auth — the deactivate mirror:
    a stolen access token alone cannot strip the factor).

    DELETE /api/v1/auth/webauthn/<credential_id>/  {"password"}
    → 200 {"message": "Passkey removed"}

    P145 (audit 1's M-03): the view-level rate limit — the audit's
    unnamed gap (the remove verifies a password and, like the
    pre-P145 change-password, carried no budget of its own).
    """
    from apps.core.services import webauthn_service

    serializer = WebauthnRemoveSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        # P194/M-08: the sid plumbed like the mfa deactivate seam —
        # the removal's step-up window is session-lineage-bound
        from apps.core.services import mfa_service as _mfa_sid

        webauthn_service.remove_credential(
            _mfa_caller(request),
            credential_id,
            serializer.validated_data["password"],
            sid=_mfa_sid.actor_sid(request),
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response({"message": "Passkey removed"})


# ═══════════════════════════════════════════════════════════════════════════
# P336/C6 — the recovery-code regeneration (the audit reports' L-02)
# ═══════════════════════════════════════════════════════════════════════════


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@ratelimit(key="user_or_ip", rate="config.ratelimits.mfa_deactivate_user", block=True)
def mfa_regenerate_recovery_codes_view(request: Request) -> Response:
    """Mint a fresh recovery-code set — the step-up-gated re-mint.

    POST /api/v1/auth/mfa/regenerate-recovery-codes/  (no body)
    → 200 {"recovery_codes": ["<32-hex>" × 8], "remaining": 8}

    Recovery codes could only be minted at enrolment; this seam revokes
    every live code of the caller and mints eight fresh ones — shown
    ONCE in this response and never again (digests are what persist).
    The caller must hold a confirmed authenticator (a TOTP-less caller
    answers the typed 400 ``mfa_not_enabled`` — there is no set to
    regenerate) and a fresh step-up window stamped for the
    ``recovery_codes`` scope on the caller's OWN session lineage (the
    view threads the verified token's sid — the P149 doctrine). A
    window-less call answers the typed 403 ``mfa_step_up_required`` (the
    envelope's details carry the scope + the TTL + the factor — the same
    family the disarm answers); the client renders the step-up ceremony
    on it and re-fires.

    Rate limit: the credential-mutation sibling's budget
    (MFA_DEACTIVATE_RATELIMIT_USER — the regeneration is the disarm's
    weight: a destructive, step-up-gated, low-frequency act; the brute
    force of the codes themselves is bounded by the 128-bit mint, never
    by this budget).
    """
    from apps.core.services import mfa_service

    try:
        payload = mfa_service.regenerate_recovery_codes(
            _mfa_caller(request),
            sid=mfa_service.actor_sid(request),
        )
    except ValidationError as e:
        return _typed_envelope(e, status.HTTP_400_BAD_REQUEST)
    return Response(payload)
