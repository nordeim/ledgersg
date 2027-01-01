"""
P340 / A3 + A4 — the step-up contract's own list, completed.

The MFA views document the gated family as "every sensitive seam
(filing / payments / gst_payment / exports / role grants)". Two seams
in that list were only half-gated:

* ``role grants`` — ``change_member_role`` called ``require_step_up``
  but ``invite_member`` (a membership IS a grant — an attacker invited
  as Owner) and ``revoke_membership`` did not;
* ``payments`` — ``allocate`` called it but payment creation without
  allocations and ``void`` did not.

A stolen factor-holding session could therefore add an Owner, remove
members, post or void payments without a fresh factor. These rows pin
the typed 403 for a factor-holding, window-less actor and the pass
once the session-bound window is open — the three-tier doctrine every
standing gate rides (a factor-less actor is untouched).
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import TYPE_CHECKING, Any

import pytest
from rest_framework import status

from apps.core.models import (
    AppUser,
    BankAccount,
    FiscalPeriod,
    Organisation,
    UserOrganisation,
)
from tests.security.test_step_up_policy_p194 import (
    _OLD_PW,
    _assert_step_up_refusal,
    _enroll_passkey,
    _open_step_up_window,
    _sid_client,
)

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

MEMBERS = "/api/v1/{org_id}/members/"
MEMBER = "/api/v1/{org_id}/members/{membership_id}/"
RECEIVE = "/api/v1/{org_id}/banking/payments/receive/"
VOID = "/api/v1/{org_id}/banking/payments/{payment_id}/void/"
CONTACTS = "/api/v1/{org_id}/invoicing/contacts/"


def _factor_owner(
    test_user: AppUser, test_organisation: Organisation
) -> tuple[Any, APIClient, str]:
    """The fixture Owner armed with a live passkey (the factor) + a
    client bound to a fresh session lineage (no step-up window yet)."""
    test_user.set_password(_OLD_PW)
    test_user.save(update_fields=["password"])
    authenticator = _enroll_passkey(test_user)
    client, sid, _pw = _sid_client(test_user)
    return authenticator, client, sid


def _invitee() -> AppUser:
    return AppUser.objects.create_user(
        email=f"p340-invitee-{uuid.uuid4().hex[:8]}@example.sg",
        password=_OLD_PW,
        full_name="P340 Invitee",
    )


def _invite_payload(org: Organisation, invitee: AppUser) -> dict[str, str]:
    owner_role_id = UserOrganisation.objects.get(user__isnull=False, org=org).role_id
    return {"email": invitee.email, "role_id": str(owner_role_id)}


# ---------------------------------------------------------------------------
# A3 — role grants: invite + revoke
# ---------------------------------------------------------------------------


def test_invite_member_refuses_a_factor_holding_actor_without_the_window(
    test_user: AppUser, test_organisation: Organisation
) -> None:
    _authenticator, client, _sid = _factor_owner(test_user, test_organisation)
    url = MEMBERS.format(org_id=test_organisation.id)

    response = client.post(url, _invite_payload(test_organisation, _invitee()), format="json")

    _assert_step_up_refusal(response, "role_grants")


def test_invite_member_passes_once_the_role_grants_window_is_open(
    test_user: AppUser, test_organisation: Organisation
) -> None:
    authenticator, client, sid = _factor_owner(test_user, test_organisation)
    _open_step_up_window(test_user, authenticator, sid, scope="role_grants")
    url = MEMBERS.format(org_id=test_organisation.id)

    response = client.post(url, _invite_payload(test_organisation, _invitee()), format="json")

    assert response.status_code == status.HTTP_201_CREATED, response.data


def test_revoke_membership_refuses_a_factor_holding_actor_without_the_window(
    test_user: AppUser, test_organisation: Organisation
) -> None:
    from apps.core.services import membership_service

    _authenticator, client, _sid = _factor_owner(test_user, test_organisation)
    membership = membership_service.invite_member(
        org=test_organisation,
        invited_by=test_user,
        email=_invitee().email,
        role_id=uuid.UUID(_invite_payload(test_organisation, _invitee())["role_id"]),
    actor=None,
    )

    response = client.delete(
        MEMBER.format(org_id=test_organisation.id, membership_id=membership.id)
    )

    _assert_step_up_refusal(response, "role_grants")


# ---------------------------------------------------------------------------
# A4 — payments: create without allocations + void
# ---------------------------------------------------------------------------


def _seed_payment_sequences(org: Organisation, fiscal_year: Any) -> None:
    """The payment seams allocate their document numbers through the
    org's sequences (the banking suites' own fixture shape)."""
    from apps.core.models import DocumentSequence, FiscalPeriod

    for doc_type, prefix in (("PAYMENT_RECEIVED", "RCPT"), ("PAYMENT_MADE", "PAY")):
        DocumentSequence.objects.get_or_create(
            org=org, document_type=doc_type, defaults={"prefix": prefix, "next_number": 1}
        )
    FiscalPeriod.objects.get_or_create(
        org=org,
        fiscal_year=fiscal_year,
        period_number=11,
        defaults={
            "label": "November 2026",
            "start_date": date(2026, 11, 1),
            "end_date": date(2026, 11, 30),
            "is_open": True,
        },
    )


def _payment_fixtures(
    test_organisation: Organisation,
    test_accounts: dict[str, Any],
    test_fiscal_period: FiscalPeriod,
    client: Any,
) -> tuple[str, str]:
    """A customer contact (through the API) + a bank account row."""
    _seed_payment_sequences(test_organisation, test_fiscal_period.fiscal_year)
    contact = client.post(
        CONTACTS.format(org_id=test_organisation.id),
        {
            "name": "P340 Customer",
            "contact_type": "CUSTOMER",
            "is_customer": True,
            "is_supplier": False,
            "email": f"p340-{uuid.uuid4().hex[:8]}@example.invalid",
            "address_line_1": "2 Probe Road",
            "city": "Singapore",
            "country": "SG",
        },
        format="json",
    )
    assert contact.status_code == status.HTTP_201_CREATED, contact.data
    bank = _bank_account_row_unique(test_organisation)
    return str(contact.data["id"]), str(bank.id)


def _bank_account_row_unique(org: Organisation) -> BankAccount:
    """The P194 helper's shape with a GL code the ``test_accounts``
    fixture does not seed (1100 collides with the standard chart)."""
    from apps.core.models import Account, BankAccount

    gl = Account.objects.create(
        org=org,
        code="1190",
        name="P340 Gate GL Account",
        account_type="ASSET",
        is_active=True,
        is_bank=True,
    )
    return BankAccount.objects.create(
        id=uuid.uuid4(),
        org=org,
        account_name="P340 Gate Account",
        account_number="123-654-987",
        bank_name="Test Bank",
        currency="SGD",
        gl_account=gl,
        is_active=True,
    )


def _receive_payload(contact_id: str, bank_id: str) -> dict[str, object]:
    return {
        "contact_id": contact_id,
        "bank_account_id": bank_id,
        "payment_date": "2026-11-10",
        "amount": "109.00",
        "currency": "SGD",
        "exchange_rate": "1.000000",
        "payment_method": "BANK_TRANSFER",
        "allocations": [],
    }


def test_payment_create_without_allocations_refuses_without_the_window(
    test_user: AppUser,
    test_organisation: Organisation,
    test_accounts: dict[str, Any],
    test_fiscal_period: FiscalPeriod,
) -> None:
    _authenticator, client, _sid = _factor_owner(test_user, test_organisation)
    contact_id, bank_id = _payment_fixtures(
        test_organisation, test_accounts, test_fiscal_period, client
    )

    response = client.post(
        RECEIVE.format(org_id=test_organisation.id),
        _receive_payload(contact_id, bank_id),
        format="json",
    )

    _assert_step_up_refusal(response, "payments")


def test_payment_void_refuses_without_the_window_and_passes_with_it(
    test_user: AppUser,
    test_organisation: Organisation,
    test_accounts: dict[str, Any],
    test_fiscal_period: FiscalPeriod,
) -> None:
    authenticator, client, sid = _factor_owner(test_user, test_organisation)
    contact_id, bank_id = _payment_fixtures(
        test_organisation, test_accounts, test_fiscal_period, client
    )
    _open_step_up_window(test_user, authenticator, sid, scope="payments")
    created = client.post(
        RECEIVE.format(org_id=test_organisation.id),
        _receive_payload(contact_id, bank_id),
        format="json",
    )
    assert created.status_code == status.HTTP_201_CREATED, created.data
    payment_id = created.data["id"]

    # a DIFFERENT lineage (no window) tries to void it
    # a DIFFERENT lineage of the SAME factor-holding user (no window); a
    # fresh enrolment would fence the first lineage (the P184 rule).
    other_client, _other_sid, _pw = _sid_client(test_user)
    refused = other_client.post(
        VOID.format(org_id=test_organisation.id, payment_id=payment_id),
        {"reason": "P340 window-less void"},
        format="json",
    )
    _assert_step_up_refusal(refused, "payments")

    allowed = client.post(
        VOID.format(org_id=test_organisation.id, payment_id=payment_id),
        {"reason": "P340 void inside the window"},
        format="json",
    )
    assert allowed.status_code == status.HTTP_200_OK, allowed.data
