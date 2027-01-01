"""
Organisation service for LedgerSG.

Handles organisation lifecycle management including:
- Organisation creation with CoA seeding
- Organisation updates
- GST registration toggle
- Fiscal year management
"""

import uuid
from datetime import date, timedelta
from typing import Any

from django.db import IntegrityError, connection, transaction

from apps.core.models import (
    AppUser,
    FiscalPeriod,
    FiscalYear,
    Organisation,
    Role,
    UserOrganisation,
)
from common.exceptions import ValidationError


def _integrity_error_is_uen_unique(exc: Exception) -> bool:
    """P217 (the 2026-12-15 audits' A3-L03/LSG-L04): only the UEN
    unique constraint (``organisation_uen_key``, SQLSTATE 23505) is
    the UEN-duplicate fact; every other integrity violation is a
    different fact and must surface the honest typed error naming the
    constraint."""
    cause = getattr(exc, "__cause__", None) or exc
    sqlstate = (
        getattr(cause, "sqlstate", None)
        or getattr(exc, "pgcode", None)
        or ""
    )
    constraint = (
        getattr(getattr(cause, "diag", None), "constraint_name", None)
        or ""
    )
    return sqlstate == "23505" and constraint in ("", "organisation_uen_key")


def _integrity_refused(exc: Exception) -> ValidationError:
    """The honest typed re-raise for a non-UEN integrity failure — the
    constraint's own name rides the message (the P201 period-path
    doctrine)."""
    cause = getattr(exc, "__cause__", None) or exc
    constraint = (
        getattr(getattr(cause, "diag", None), "constraint_name", None)
        or ""
    )
    name = constraint or str(cause)[:80]
    return ValidationError(
        f"The change was refused by a database constraint ({name}) — "
        "the values violate the schema's own rules.",
        code="integrity_refused",
    )

def create_organisation(
    user: AppUser,
    name: str,
    legal_name: str = "",
    uen: str | None = "",
    entity_type: str = "",
    gst_registered: bool = False,
    gst_reg_number: str = "",
    gst_reg_date: date | None = None,
    fy_start_month: int = 1,
    base_currency: str = "SGD",
    **kwargs: Any,
) -> Organisation:
    """
    Create a new organisation with full setup.

    P197 (the verified-email gates): the typed ``email_not_verified``
    refusal at the tenancy-consuming step — the P154 claim-gate shape
    reused (the login gate already refuses the unverified SESSION; this
    gate is the defense-in-depth for a pre-wave token inside its TTL or
    any fixture mint: an unverified creator NEVER mints tenancy). The
    typed shape is safe (the caller is authenticated — no enumeration
    surface, unlike the state-blind login gate).
    """
    # P197: the verified gate — BEFORE any seed (the refusal is total:
    # no org row, no CoA, no fiscal year, no role, no membership).
    if user.email_verified_at is None:
        raise ValidationError(
            "Your email address is not verified yet. Verify the link we "
            "emailed you (POST /auth/verify-email/ re-sends the single-use "
            "link, then follow it), then create the organisation again.",
            code="email_not_verified",
        )

    # Set default entity_type if empty
    if not entity_type:
        entity_type = "PRIVATE_LIMITED"

    # P206 (audit 2026-12-13 report 1's F-03): a BLANK UEN stores NULL,
    # not the empty string — the schema's ``uen VARCHAR(20) UNIQUE``
    # treats '' as a VALUE, so the second UEN-less org collided on the
    # constraint and read the twice-false "UEN already exists" message
    # (a caller who filed no UEN at all). PG's UNIQUE holds NULLs
    # distinct: the normalisation lets UEN-less orgs register while a
    # REAL duplicate still refuses.
    normalised_uen: str | None = (
        uen.strip() if isinstance(uen, str) else uen
    ) or None

    # P240/M06-deeper (ADR-P240): the lazy expiry materialises BEFORE
    # the create — the serializer gate runs it for the API path, but
    # the service is its own seam (direct callers, the command
    # channels): an expired unverified reservation is no reservation
    # at all, so the freed UEN must not collide on the UNIQUE.
    if normalised_uen:
        from apps.core.services.uen_claim_service import release_expired_claims

        release_expired_claims()

    with transaction.atomic():
        # Create organisation
        try:
            org = Organisation.objects.create(
                name=name,
                legal_name=legal_name or name,
                uen=normalised_uen,
                entity_type=entity_type,
                gst_registered=gst_registered,
                gst_reg_number=gst_reg_number,
                gst_reg_date=gst_reg_date,
                fy_start_month=fy_start_month,
                base_currency=base_currency,
                **kwargs,
            )
        except IntegrityError as exc:
            from rest_framework import serializers

            if not _integrity_error_is_uen_unique(exc):
                raise _integrity_refused(exc) from exc
            raise serializers.ValidationError(
                {
                    "uen": (
                        "This UEN cannot be registered here — verified "
                        "entity ownership is required. If this is your "
                        "entity's UEN, complete ownership verification "
                        "with the operator."
                    )
                }
            ) from exc

        # P14/C-1: set the RLS tenant context BEFORE any seeding. Under the
        # documented runtime role (ledgersg_app, non-superuser) every seed
        # below INSERTs tenant rows (coa.account, core.fiscal_year,
        # core.role, gst.tax_code, core.user_organisation) whose RLS
        # WITH CHECK requires app.current_org_id to be THIS org — the
        # route is non-org-scoped so the middleware's context is '' (the
        # membership cache path never sees the new org either). Without
        # this set_config the whole flow 500s with
        # InsufficientPrivilege (runtime-reproduced in the 2026-11-24
        # audit, C-1). set_config(..., true) is transaction-local — the
        # same atomic block, the same connection, no leakage.
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('app.current_org_id', %s, true)",
                [str(org.id)],
            )

        # P240/M06-deeper (ADR-P240): the claim-then-verify seam —
        # creating an org WITH a UEN CLAIMS the reservation: a PENDING
        # core.uen_claim row, time-limited (the UEN_CLAIM_WINDOW_DAYS
        # window), lands in the SAME transaction (the seed placement
        # doctrine — the RLS WITH CHECK needs the tenant context set
        # above). The reservation itself is the org row's uen (the
        # UNIQUE keeps protecting); the claim row carries the
        # WHO/WHEN/WHAT-EVIDENCE trail. A UEN-less org claims nothing.
        if normalised_uen:
            from apps.core.services import uen_claim_service

            uen_claim_service.claim_uen_for_new_org(
                org, user, legal_name or name
            )

        # Seed Chart of Accounts via PostgreSQL function
        _seed_chart_of_accounts(org.id, gst_registered)

        # Create first fiscal year
        _create_first_fiscal_year(org, fy_start_month)

        # Assign user as Owner
        _assign_owner_role(org, user)

        # Seed default tax codes
        _seed_tax_codes(org.id)

    return org


def _seed_chart_of_accounts(org_id: uuid.UUID, gst_registered: bool) -> None:
    """
    Seed default Chart of Accounts via PostgreSQL function.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT core.seed_default_chart_of_accounts(%s, %s)", [str(org_id), gst_registered]
        )


def _seed_gst_control_accounts(org_id: uuid.UUID) -> None:
    """
    Seed the GST control accounts for a newly GST-registered org.

    Mirrors the GST-conditional block of
    core.seed_default_chart_of_accounts (1600 GST Input Tax, 2600 GST
    Output Tax, 2610 GST Payable / Receivable) without re-running the
    whole (non-idempotent) chart seed. Idempotent per account code.
    """
    from apps.core.models import Account, AccountSubType, AccountType

    asset_type = AccountType.objects.get(code="ASSET")
    liability_type = AccountType.objects.get(code="LIABILITY")
    current_asset = AccountSubType.objects.get(code="CURRENT_ASSET")
    tax_payable = AccountSubType.objects.get(code="TAX_PAYABLE")

    assets_parent = Account.objects.filter(org_id=org_id, code="1000").first()
    liabilities_parent = Account.objects.filter(org_id=org_id, code="2000").first()

    definitions = [
        (
            "1600",
            "GST Input Tax",
            asset_type,
            current_asset,
            assets_parent,
            "TX",
        ),
        (
            "2600",
            "GST Output Tax",
            liability_type,
            tax_payable,
            liabilities_parent,
            "SR",
        ),
        (
            "2610",
            "GST Payable / Receivable",
            liability_type,
            tax_payable,
            liabilities_parent,
            None,
        ),
    ]

    for code, name, acc_type, sub_type, parent, tax_default in definitions:
        # P265 (django-stubs 6.0.9 alignment): the stubs narrowed
        # get_or_create's defaults to str | int | Combinable — narrower
        # than both runtime-correct values here (an AccountType FK
        # instance for account_type; a nullable str for the nullable
        # tax_code_default). The dict is Any-typed at the call seam;
        # the values themselves are typed by the definitions list.
        defaults: dict[str, Any] = {
            "name": name,
            "account_type": acc_type,
            "account_sub_type": sub_type,
            "parent": parent,
            "is_system": True,
            "tax_code_default": tax_default,
            "is_active": True,
        }
        Account.objects.get_or_create(
            org_id=org_id,
            code=code,
            defaults=defaults,
        )


def _seed_tax_codes(org_id: uuid.UUID) -> None:
    """
    Seed default IRAS tax codes.
    """
    from apps.gst.services.tax_code_service import TaxCodeService

    TaxCodeService.seed_default_tax_codes(org_id)


def _create_first_fiscal_year(org: Organisation, start_month: int) -> None:
    """
    Create the first fiscal year with periods.

    P340: the year created is the one that CONTAINS today. The pre-fix
    shape started every non-calendar year in the current calendar year,
    so a December (or June, April …) start month created on an earlier
    month seeded a year that lay entirely in the FUTURE — no period
    covered today and the organisation could not post anything dated
    today ("No open fiscal period found").
    """
    today = timezone.localdate()
    current_year = today.year
    start_year = current_year if start_month <= today.month else current_year - 1

    # Calculate fiscal year dates
    if start_month == 1:
        # Calendar year
        start_date = date(current_year, 1, 1)
        end_date = date(current_year, 12, 31)
        label = f"FY{current_year}"
    else:
        # Non-calendar year (e.g., Apr-Mar)
        start_date = date(start_year, start_month, 1)
        end_date = date(start_year + 1, start_month, 1) - timedelta(days=1)
        label = f"FY{start_year}-{start_year + 1}"

    # Create fiscal year
    fiscal_year = FiscalYear.objects.create(
        org=org,
        label=label,
        start_date=start_date,
        end_date=end_date,
        is_closed=False,
    )

    # Create fiscal periods (months)
    _create_fiscal_periods(org, fiscal_year, start_date, end_date)


def _create_fiscal_periods(
    org: Organisation, fiscal_year: FiscalYear, start_date: date, end_date: date
) -> None:
    """
    Create fiscal periods (months) for a fiscal year.
    """
    from calendar import month_name

    current_date = start_date
    period_number = 1

    while current_date <= end_date:
        # Calculate period end (last day of month)
        if current_date.month == 12:
            period_end = date(current_date.year, 12, 31)
        else:
            period_end = date(current_date.year, current_date.month + 1, 1) - timedelta(days=1)

        # Ensure we don't exceed fiscal year end
        if period_end > end_date:
            period_end = end_date

        # Create period
        FiscalPeriod.objects.create(
            org=org,
            fiscal_year=fiscal_year,
            label=f"{month_name[current_date.month]} {current_date.year}",
            period_number=period_number,
            start_date=current_date,
            end_date=period_end,
            is_open=True,
        )

        # Move to next month
        if current_date.month == 12:
            current_date = date(current_date.year + 1, 1, 1)
        else:
            current_date = date(current_date.year, current_date.month + 1, 1)

        period_number += 1


def _assign_owner_role(org: Organisation, user: AppUser) -> None:
    """
    Assign the user as Owner of the organisation.
    """
    # Create Owner role if it doesn't exist
    role, created = Role.objects.get_or_create(
        org=org,
        name="Owner",
        defaults={
            "description": "Full access to the organisation",
            "can_manage_org": True,
            "can_manage_users": True,
            "can_manage_coa": True,
            "can_create_invoices": True,
            "can_approve_invoices": True,
            "can_void_invoices": True,
            "can_create_journals": True,
            "can_manage_banking": True,
            "can_file_gst": True,
            "can_view_reports": True,
            "can_export_data": True,
            "is_system": True,
        },
    )

    # P286/A1 (the self-audit of P285/C3): the demotion runs FIRST —
    # demote-then-create, never create-then-demote. Two reasons, both
    # load-bearing:
    # (a) the P285 shape left the GUC at the LAST prior org after the
    #     loop, so every later query in create_organisation's atomic
    #     (the tax-code seed at the call site's next line, and anything
    #     after) ran under the WRONG org's RLS context — the serving
    #     role's tax-code INSERTs were refused (rls_insert_tax_code
    #     checks org_id = core.current_org_id()) and the whole creation
    #     rolled back; the pytest lane's superuser connection made RLS
    #     inert and never saw it.
    # (b) the v1.2.98 one-default partial unique index
    #     (uq_user_organisation_one_default) cannot tolerate the
    #     create-then-demote order — the new default would collide with
    #     the undemoted prior inside the same transaction.
    # The prior rows belong to OTHER orgs, so each row's UPDATE rides
    # that org's own RLS context (the accept_invitation precedent:
    # set_config is transaction-local and re-settable per row inside
    # the caller's atomic block).
    prior_defaults = list(
        UserOrganisation.objects.filter(user=user, is_default=True)
        .exclude(org=org)
        .select_related("org")
    )
    for membership in prior_defaults:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('app.current_org_id', %s, true)",
                [str(membership.org_id)],
            )
        membership.is_default = False
        membership.save(update_fields=["is_default", "updated_at"])

    # P286/A1: the GUC RESTORE — the demotion loop re-pointed the
    # context at the prior orgs; the membership INSERT (and everything
    # after this call in create_organisation's atomic) must ride the
    # NEW org's own context.
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT set_config('app.current_org_id', %s, true)",
            [str(org.id)],
        )

    # Create user-organisation membership (AFTER the demotion — the
    # one-default invariant holds at every statement boundary now)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        accepted_at=timezone.now(),
    )

    # P150/H-01: the bootstrap grandfather — a brand-new Owner is
    # factor-less by construction (the enrolment journey needs a live
    # session first); the 14-day enrolment deadline is the countdown
    # to the mandatory-second-factor doctrine. Only stamped when
    # factor-less (an enrolled creator never needs it).
    from datetime import timedelta

    from apps.core.models import TotpDevice, WebauthnCredential

    _has_factor = TotpDevice.objects.filter(
        user_id=user.id, revoked_at=None, confirmed_at__isnull=False
    ).exists() or WebauthnCredential.objects.filter(
        user_id=user.id, revoked_at=None
    ).exists()
    if not _has_factor and user.mfa_enrolment_deadline is None:
        AppUser.objects.filter(pk=user.pk).update(
            mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
            updated_at=timezone.now(),
        )

    # P85/F-07: the membership-cache seam — the new membership is a
    # GRANT (a positive cache entry for it cannot exist yet), but the
    # invalidation call is placed here so every membership mutation in
    # this service carries the seam by construction: the future revoke/
    # role-change surfaces copy this line rather than re-discovering
    # the cache dance (the B-9 window the audit registered).
    from common.membership_cache import invalidate

    invalidate(user.id, org.id)


# Fields the service layer may update (mirrors the PATCH view's allowlist;
# regulatory fields like gst_registered/gst_reg_number belong to
# toggle_gst_registration, and id/created_at/updated_at are immutable).
UPDATABLE_ORG_FIELDS = {
    "name",
    "legal_name",
    "uen",
    "entity_type",
    "address_line_1",
    "address_line_2",
    "city",
    "postal_code",
    "country",
    "contact_email",
    "contact_phone",
    "base_currency",
    "peppol_participant_id",
    "invoicenow_enabled",
}


def update_organisation(org: Organisation, **kwargs: Any) -> Organisation:
    """
    Update organisation settings (allow-listed fields only, P5/M-6).

    Unknown or protected keys are ignored (the HTTP layer filters too —
    this is the service-boundary defence in depth; a direct caller must
    not be able to setattr id/created_at/gst_* on the model).
    """
    import logging

    logger = logging.getLogger(__name__)

    applied = False
    for key, value in kwargs.items():
        if key in UPDATABLE_ORG_FIELDS:
            # P206 (F-03's update twin): a PATCH clearing the UEN stores
            # NULL (the same distinct-NULL semantics as the create
            # path), never the empty string.
            if key == "uen" and isinstance(value, str) and not value.strip():
                value = None
            setattr(org, key, value)
            applied = True
        else:
            logger.warning("update_organisation ignored non-updatable field %r", key)

    if applied:
        try:
            org.save()
        except IntegrityError as exc:
            from rest_framework import serializers

            if not _integrity_error_is_uen_unique(exc):
                raise _integrity_refused(exc) from exc
            raise serializers.ValidationError(
                {
                    "uen": (
                        "This UEN cannot be registered here — verified "
                        "entity ownership is required. If this is your "
                        "entity's UEN, complete ownership verification "
                        "with the operator."
                    )
                }
            ) from exc
    return org


def toggle_gst_registration(
    org: Organisation, registered: bool, reg_number: str = "", reg_date: date | None = None
) -> Organisation:
    """
    Toggle GST registration status.
    """
    if registered:
        if not reg_number:
            raise ValidationError("GST registration number is required.")
        if not reg_date:
            raise ValidationError("GST registration date is required.")

        was_registered = org.gst_registered
        org.gst_registered = True
        org.gst_reg_number = reg_number
        org.gst_reg_date = reg_date

        # Seed the GST control accounts on a NEW registration (P5/M-5: the
        # old `if not org.gst_reg_number` guard ran AFTER the assignment
        # above and was always False — the accounts were never seeded and
        # GST-bearing journal postings failed closed). Targeted insert: the
        # full chart seed is not idempotent (sequences + accounts would
        # collide with what create_organisation already seeded).
        if not was_registered:
            _seed_gst_control_accounts(org.id)
    else:
        org.gst_registered = False
        org.gst_reg_number = ""
        org.gst_reg_date = None

    org.save()
    return org


# Need to import here to avoid circular dependency
from django.utils import (  # noqa: E402 — deliberate end-of-file import (Django circular-avoidance)
    timezone,  # noqa: E402 — the deliberate end-of-file import (Django circular-avoidance)
)
