"""
Custom user model for LedgerSG.

Extends AbstractBaseUser to use email as the username.
Maps to core.app_user table.
"""

from datetime import UTC, datetime
from typing import Any

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models

from common.models import BaseModel


class AppUserManager(BaseUserManager["AppUser"]):
    """Custom manager for AppUser."""

    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> "AppUser":
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> "AppUser":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


class AppUser(AbstractBaseUser, BaseModel):
    """
    Custom user model with email as username.

    Maps to core.app_user table.
    """

    email = models.EmailField(
        unique=True,
        db_column="email",
        verbose_name="email address",
    )
    password = models.CharField(
        max_length=128,
        db_column="password",
    )
    full_name = models.CharField(
        max_length=255,
        db_column="full_name",
    )
    phone = models.CharField(
        max_length=50,
        blank=True,
        db_column="phone",
    )

    # Status flags
    is_active = models.BooleanField(
        default=True,
        db_column="is_active",
    )
    is_staff = models.BooleanField(
        default=False,
        db_column="is_staff",
    )
    is_superuser = models.BooleanField(
        default=False,
        db_column="is_superuser",
    )

    # Timestamps (standard Django fields)
    last_login = models.DateTimeField(
        null=True,
        blank=True,
        db_column="last_login",
    )
    date_joined = models.DateTimeField(
        auto_now_add=True,
        db_column="date_joined",
    )
    password_changed_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="password_changed_at",
    )
    # P101/A14: the account-security state (schema v1.2.10) — the
    # lockout pair (the counter + the lock expiry the login gate
    # consults) and the email-verification stamp (NULL until the user
    # proves control of the mailbox via the verification token).
    failed_login_attempts = models.IntegerField(
        default=0,
        db_column="failed_login_attempts",
        help_text="Consecutive failed logins since the last success",
    )
    locked_until = models.DateTimeField(
        null=True,
        blank=True,
        db_column="locked_until",
        help_text="Lockout expiry; NULL when unlocked",
    )
    email_verified_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="email_verified_at",
        help_text="NULL until the email-verification token is confirmed",
    )
    # P137/H-02 (v1.2.32): the breach-corpus alert once-stamp — the
    # login-path screen's dedup (NULL = the user has not yet been
    # alerted for the current corpus; the daily sweep re-screens).
    breach_alerted_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="breach_alerted_at",
        help_text="the breach-alert once-stamp (NULL = not yet alerted for this corpus)",
    )
    # P141/register-row-1 (v1.2.34): the breach-alert escalation stamp —
    # written by the alert trio beside the once-stamp; cleared by BOTH
    # password-change paths (the reset token + the settings change);
    # never by the operator unlock. The login gate reads it AFTER the
    # password verdict, BEFORE the second-factor gates.
    password_reset_required_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="password_reset_required_at",
        help_text=(
            "the breach-alert escalation stamp (NULL = no forced reset "
            "demanded; non-NULL = every login is refused with the typed "
            "password_reset_required until a password change clears it)"
        ),
    )
    # P139/H-02 (v1.2.33): the user-level step-up window stamp — written
    # by BOTH factor paths (the totp path also keeps the P137
    # device-row stamp); read by every seam gate when the actor holds
    # any confirmed second factor.
    mfa_step_up_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="mfa_step_up_at",
        help_text=(
            "the user-level step-up stamp (5 minutes; NULL = no window open) — "
            "both factor paths write it"
        ),
    )
    # P149/Leg B (v1.2.38): the sid (session-lineage id) whose step-up
    # opened the window — the stamp AND the sid must BOTH match the
    # caller (audit 1's M-06b / report _3's F-12: another session's
    # step-up no longer opens the window); NULL = no window.
    mfa_step_up_sid = models.CharField(
        max_length=32,
        null=True,
        blank=True,
        db_column="mfa_step_up_sid",
        help_text=(
            "the sid claim of the stepping session (the window is "
            "session-lineage-bound, never user-wide)"
        ),
    )
    # P202/Leg A (v1.2.59, report 7's R5-I2): the scope the ceremony was
    # opened FOR — the window key's third member. A window covers its
    # OWN scope plus every NON-stamped scope; the two crown jewels
    # (filing / role_grants) demand a window stamped for themselves
    # (one fresh code no longer opens every gated seam). NULL = an
    # unstamped window (a pre-change row, a ceremony without the scope
    # param) — the shared model for ordinary scopes, a re-step-up for
    # the stamped pair; never a silent pass.
    mfa_step_up_scope = models.CharField(
        max_length=32,
        null=True,
        blank=True,
        db_column="mfa_step_up_scope",
        help_text=(
            "the step-up scope the ceremony was opened for (filing / "
            "role_grants demand their own stamp; NULL = the shared "
            "window for ordinary scopes)"
        ),
    )

    # P150/H-01 (v1.2.39): the enrolment deadline — the 14-day
    # grandfather for a factor-less PRIVILEGED role-holder (the
    # org-creation bootstrap Owner + the pre-P139 memberships). Within
    # the window the sensitive seams pass (the countdown); past it the
    # typed MfaEnrolmentRequired refusal. NULL + no factor + no
    # privileged role = the opt-in contract unchanged; NULL + no
    # factor + privileged = the refusal (no window ever granted).
    mfa_enrolment_deadline = models.DateTimeField(
        null=True,
        blank=True,
        db_column="mfa_enrolment_deadline",
        help_text=(
            "the privileged-class MFA enrolment deadline (the 14-day "
            "grandfather; NULL = no window — the enrolled and the "
            "unprivileged never consult it)"
        ),
    )

    # P229 (v1.2.72): the access-revocation cutoff — the resource-layer
    # check (CORSJWTAuthentication.get_user) refuses an access token
    # whose iat names a second strictly before this instant's whole
    # second (floored; a same-second mint survives — the JWT iat claim
    # carries whole seconds). The epoch default means every pre-rung
    # token passes; the stamp is opt-in per security event
    # (_blacklist_all_user_tokens: the TOTP arm/disarm, the passkey
    # arm/remove, the password change, the email-token reset — the
    # logout-everywhere family).
    access_revoked_before = models.DateTimeField(
        null=False,
        default=datetime(1970, 1, 1, tzinfo=UTC),
        db_column="access_revoked_before",
        help_text=(
            "the access-revocation cutoff (the six-event "
            "logout-everywhere family); an access token minted strictly "
            "before this instant's whole second is refused at the "
            "resource layer (a same-second mint survives)"
        ),
    )

    # P243 (v1.2.82): the MONOTONIC SECURITY EPOCH — the five
    # 2026-12-18 audit reports' M01/M02 rows (the same-second residual
    # of the cutoff's floored strict-< comparison + the unlocked
    # refresh mint-span race). Every security-lifecycle event bumps it
    # atomically; both minting surfaces stamp the CURRENT value into
    # the tv claim; the resource layer exact-matches (a MISSING tv
    # reads as 0 — the pre-rung token back-compat: existing tokens
    # keep working, the first event kills them). The +1s-stamp
    # alternative was REJECTED: it would refuse the breach-corpus
    # discovery login's own fresh mint (the P137 availability
    # doctrine).
    token_version = models.IntegerField(
        null=False,
        default=0,
        db_column="token_version",
        help_text=(
            "the monotonic security epoch (P243): bumped by every "
            "security-lifecycle event; the tv claim exact-match at the "
            "resource layer closes the same-second cutoff residual by "
            "construction"
        ),
    )

    objects = AppUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        managed = False
        db_table = 'core"."app_user'
        verbose_name = "user"
        verbose_name_plural = "users"

    def __str__(self) -> str:
        return self.email
