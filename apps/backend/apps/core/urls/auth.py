"""
Auth URL configuration.
"""

from django.urls import path

from apps.core.views import auth, members

urlpatterns = [
    path("register/", auth.register_view, name="auth-register"),
    path("login/", auth.login_view, name="auth-login"),
    path("refresh/", auth.refresh_view, name="auth-refresh"),
    path("logout/", auth.logout_view, name="auth-logout"),
    path("me/", auth.me_view, name="auth-me"),
    path("change-password/", auth.change_password_view, name="auth-change-password"),
    path("organisations/", auth.my_organisations_view, name="auth-organisations"),
    # Registered in the ACTIVE url package — it existed only in the
    # shadowed apps/core/urls.py module, so the endpoint 404'd (NEW-3).
    path("set-default-org/", auth.set_default_org_view, name="auth-set-default-org"),
    # P87 — the member's own invitation surface (NON-org-scoped by the
    # verified constraint: a pending member cannot reach org-scoped
    # routes, so accept must live here)
    path("invitations/", members.my_invitations_view, name="auth-invitations"),
    path(
        "invitations/<uuid:membership_id>/accept/",
        members.accept_invitation_view,
        name="auth-invitation-accept",
    ),
    # P89 — the email-token claim (the auth-namespace surface: the claimer
    # has no accepted membership yet — the same constraint as the P87
    # accept; the token comes from the delivered email and is bound to
    # the authenticated user's email)
    path(
        "email-invitations/claim/",
        members.claim_email_invitation_view,
        name="auth-email-invitation-claim",
    ),
    # P101/A14 — the account-security surfaces (the auth namespace, AllowAny:
    # the caller has no session BY DESIGN — the token is the capability)
    path("password-reset/", auth.password_reset_request_view, name="auth-password-reset"),
    path(
        "password-reset/confirm/",
        auth.password_reset_confirm_view,
        name="auth-password-reset-confirm",
    ),
    path("verify-email/", auth.verify_email_request_view, name="auth-verify-email"),
    path(
        "verify-email/confirm/",
        auth.verify_email_confirm_view,
        name="auth-verify-email-confirm",
    ),
    # P105/C — the user-session read surface (the account-security
    # console): the caller's own active sessions + the single-session
    # revoke. The jti is uuid4().hex (no dashes) — the str converter.
    path("sessions/", auth.sessions_list_view, name="auth-sessions"),
    path(
        "sessions/<str:jti>/",
        auth.session_revoke_view,
        name="auth-session-revoke",
    ),
    # P136/H-02 — the MFA/TOTP surfaces (authenticated; the second
    # factor is the login endpoint's totp_code rider, not a new
    # unauthenticated surface)
    path("mfa/", auth.mfa_view, name="auth-mfa"),
    path("mfa/confirm/", auth.mfa_confirm_view, name="auth-mfa-confirm"),
    path("mfa/deactivate/", auth.mfa_deactivate_view, name="auth-mfa-deactivate"),
    # P336/C6 — the recovery-code regeneration (the audit reports' L-02):
    # the step-up-gated re-mint (the live set revoked, eight fresh codes
    # shown once)
    path(
        "mfa/regenerate-recovery-codes/",
        auth.mfa_regenerate_recovery_codes_view,
        name="auth-mfa-regenerate-recovery-codes",
    ),
    # P137/H-02 — the per-operation re-verification window's front
    # door (the four seam gates read the stamp this endpoint writes)
    path("mfa/step-up/", auth.mfa_step_up_view, name="auth-mfa-step-up"),
    # P139/H-02 — the WebAuthn/passkey surfaces (the browser-credential
    # second factor: the register pair + the login/assertion pairs +
    # the management list; the remove takes the b64url credential id —
    # a path segment of [A-Za-z0-9_-] only, the b64url alphabet)
    path("webauthn/", auth.webauthn_list_view, name="auth-webauthn-list"),
    path(
        "webauthn/register/begin/",
        auth.webauthn_register_begin_view,
        name="auth-webauthn-register-begin",
    ),
    path(
        "webauthn/register/finish/",
        auth.webauthn_register_finish_view,
        name="auth-webauthn-register-finish",
    ),
    path(
        "webauthn/login/begin/",
        auth.webauthn_login_begin_view,
        name="auth-webauthn-login-begin",
    ),
    # P142 (the register's head) — the passkey passwordless login's
    # begin: the email identifies, the possession proof authenticates,
    # the password is never involved (the finish reuses the shared
    # assertion/finish route — the challenge kind's own branch)
    path(
        "webauthn/passwordless/begin/",
        auth.webauthn_passwordless_begin_view,
        name="auth-webauthn-passwordless-begin",
    ),
    path(
        "webauthn/assertion/begin/",
        auth.webauthn_assertion_begin_view,
        name="auth-webauthn-assertion-begin",
    ),
    path(
        "webauthn/assertion/finish/",
        auth.webauthn_assertion_finish_view,
        name="auth-webauthn-assertion-finish",
    ),
    path(
        "webauthn/<str:credential_id>/",
        auth.webauthn_remove_view,
        name="auth-webauthn-remove",
    ),
]
