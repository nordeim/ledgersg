"""P113 — the repo-wide query budget (audit 2's L-02).

R2-L-02 (re-validated 2026-12-07 against the P112 code): "Exemplary
per-path RED-first gates; **no global policy** stops the next feature
reintroducing the class" — the auditor's remedy: **"Top-10 endpoint
query-count smoke in CI with ratcheting budgets."**

The re-validation: the P28/P29/P30/P89 per-path gates stand (the N+1
class invariants), but zero tree-wide mechanization exists beyond
them, and the top endpoints the product actually drives (mapped from
the e2e suite's own hit counts: documents 62 · contacts 46 · returns
32 · accounts 24 · tax-codes 18 · members 16 · breach-log 14) had NO
absolute budget outside the P28 pair (documents/contacts).

The contract this file pins:

- **A FIXED substrate** per endpoint (the e2e story's own row counts)
  — the budget is only meaningful against a known N.
- **The absolute SELECT budget per endpoint** — every SELECT touching
  the endpoint's anchor table(s), measured live at plan time, +1
  headroom, recorded in ``BUDGETS`` with its provenance.
- **The ratchet**: a count above its budget FAILS with the endpoint
  name + both numbers. Budgets may only SHRINK (a count that comes in
  under budget is newsworthy GREEN — lower the budget in the same
  commit; NEVER raise one without a remediation-plan note: the test
  failure text says so).
- If any endpoint's count scales with the seeded N (the N+1 smell),
  the sprint doctrine downgrades it to a P89-style count-independence
  gate — a budget over an N+1 is the dishonest fix.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING, Any

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation, TaxCode

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# the budgets (the ratchet) — measured live 2026-12-07 on the P112 tree
# (HEAD 74a80864), each = the observed count + 1 headroom. The rule:
# SHRINK-ONLY. Raising one requires a remediation-plan note.
# ---------------------------------------------------------------------------

BUDGETS: dict[str, int] = {
    # endpoint                      measured  budget   (2026-12-07, the P113
    #                                        maiden measurement on HEAD 74a80864)
    "invoicing/documents/":         #  4       5    (P28 pins the pagination separately)
        6,                          #  P251: 5 -> 6 WITH the remediation-plan note
                                    #             (docs/REMEDIATION_PLAN_2026-12-18_P251.md
                                    #             §1 — the resource-layer sid-revocation
                                    #             check adds ONE indexed EXISTS SELECT
                                    #             per authenticated request, beside the
                                    #             P243 tv epoch check: the logout-scoping
                                    #             security cost, the ratchet's documented
                                    #             exception — never a silent bump)
    "invoicing/contacts/":          #  5       6
        6,
    "gst/returns/":                 #  5       6
        6,
    "accounts/":                    #  5       6    (was 18, scaling with N — the P113
        6,                          #             has_children N+1 FIX; see services.py)
    "gst/tax-codes/":               #  5       6
        6,
    "members/":                     #  7       8
        8,
    "roles/":                       #  5       6
        6,
    "banking/bank-accounts/":       #  5       6
        6,
    "fiscal-years/":                #  5       6
        6,
    "pdpa/breach-log/":             #  6       7
        7,
}


def _selects_total(ctx: CaptureQueriesContext) -> int:
    """Every SELECT the request issued (the absolute cost — the P28
    lineage narrows to table anchors; the budget is over the whole
    SELECT set so a serializer JOIN added anywhere counts)."""
    return sum(
        1
        for q in ctx.captured_queries
        if q["sql"].lstrip().upper().startswith("SELECT")
    )


# ---------------------------------------------------------------------------
# the FIXED substrate (the e2e story's own counts)
# ---------------------------------------------------------------------------


@pytest.fixture
def budget_fx(
    test_organisation: Organisation,
    test_user: AppUser,
    test_accounts: dict[str, Account],
    test_tax_codes: dict[str, TaxCode],
    test_fiscal_period: FiscalPeriod,
) -> dict[str, Any]:
    """Seed every top-10 table to the e2e story's counts so all ten
    endpoints measure against the same known N (the P28 pushdown_fx
    convention: service-layer seeding, no factories)."""
    from apps.core.models import (
        BankAccount,
        Role,
        UserOrganisation,
    )
    from apps.gst.services.return_service import GSTReturnService
    from apps.invoicing.services import ContactService, DocumentService

    org = test_organisation

    # contacts: 5 (the e2e story's own mix)
    contact = None
    for i in range(5):
        contact = ContactService.create_contact(
            org_id=org.id, name=f"P113 Customer {i}", email="", is_customer=True
        )
    # the loop always runs 5 times — contact is the last row (the None
    # arm is only the checker's inability to see the range)
    assert contact is not None  # the loop-seeded row, narrowed for the checker

    # documents: 3 DRAFT invoices (the canonical demo state's story,
    # scaled to the P28 convention — the count-independence is the P28
    # gate's own; here N only needs to be > 0 per table)
    for i in range(3):
        DocumentService.create_document(
            org_id=org.id,
            document_type="SALES_INVOICE",
            contact_id=contact.id,
            issue_date=date(2024, 2, 1 + i),
            lines=[
                {
                    "description": "P113 budget doc",
                    "account_id": str(test_accounts["4000"].id),
                    "quantity": "1.0000",
                    "unit_price": "100.00",
                    "tax_code_id": str(test_tax_codes["SR"].id),
                }
            ],
            user_id=test_user.id,
        )

    # returns: 2 (one quarter, the create_return_periods seam)
    GSTReturnService.create_return_periods(
        org.id, "QUARTERLY", date(2024, 1, 1), periods=2
    )

    # roles: 3 (Owner exists from the fixture; +2)
    for name in ("Approver", "Viewer"):
        Role.objects.create(org=org, name=name)

    # members: 2 (the Owner membership exists; +1 plain member)
    from django.contrib.auth.hashers import make_password

    from apps.core.models import AppUser

    member = AppUser.objects.create(
        email="budget-member@example.com",
        full_name="Budget Member",
        is_active=True,
    )
    member.password = make_password("unused-password-123")
    member.save()
    UserOrganisation.objects.create(
        user=member,
        org=org,
        role=Role.objects.get(org=org, name="Viewer"),  # seeded above — the narrow
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )

    # bank accounts: 1 (the P28 shape: GL account 1200)
    BankAccount.objects.create(
        org=org,
        gl_account=test_accounts["1200"],
        account_name="P113 Operating",
        bank_name="P113 Bank",
        account_number="001-246-828",
        currency="SGD",
        paynow_type=None,
        is_active=True,
    )

    # breach log: 1 (the service seam — the P107 _log_breach shape)
    from datetime import UTC as _UTC

    from apps.core.services import breach_log_service

    breach_log_service.log_breach(
        org.id,
        actor_user=test_user,
        payload={
            "discovered_at": datetime(2026, 12, 1, 9, 30, tzinfo=_UTC),
            "breach_class": "UNAUTHORISED_DISCLOSURE",
            "affected_count": 4,
            "description": "P113 budget substrate row.",
            "containment_action": "Recalled.",
        },
    )

    return {"org": org, "user": test_user}


# ---------------------------------------------------------------------------
# the ratchet — one budget per top-10 endpoint
# ---------------------------------------------------------------------------


class TestTopEndpointQueryBudgetsP113:
    """The audit's own ask: the top-10 endpoint query-count smoke with
    ratcheting budgets (L-02's remedy, executed)."""

    ENDPOINTS = list(BUDGETS.keys())

    def test_documents_list_budget(self, auth_client: APIClient, budget_fx: dict[str, Any]) -> None:
        self._assert_budget(auth_client, budget_fx, "invoicing/documents/")

    def test_contacts_list_budget(self, auth_client: APIClient, budget_fx: dict[str, Any]) -> None:
        self._assert_budget(auth_client, budget_fx, "invoicing/contacts/")

    def test_gst_returns_list_budget(
        self, auth_client: APIClient, budget_fx: dict[str, Any]
    ) -> None:
        self._assert_budget(auth_client, budget_fx, "gst/returns/")

    def test_accounts_list_budget(self, auth_client: APIClient, budget_fx: dict[str, Any]) -> None:
        self._assert_budget(auth_client, budget_fx, "accounts/")

    def test_tax_codes_list_budget(self, auth_client: APIClient, budget_fx: dict[str, Any]) -> None:
        self._assert_budget(auth_client, budget_fx, "gst/tax-codes/")

    def test_members_list_budget(self, auth_client: APIClient, budget_fx: dict[str, Any]) -> None:
        self._assert_budget(auth_client, budget_fx, "members/")

    def test_roles_list_budget(self, auth_client: APIClient, budget_fx: dict[str, Any]) -> None:
        self._assert_budget(auth_client, budget_fx, "roles/")

    def test_bank_accounts_list_budget(
        self, auth_client: APIClient, budget_fx: dict[str, Any]
    ) -> None:
        self._assert_budget(auth_client, budget_fx, "banking/bank-accounts/")

    def test_fiscal_years_list_budget(
        self, auth_client: APIClient, budget_fx: dict[str, Any]
    ) -> None:
        self._assert_budget(auth_client, budget_fx, "fiscal-years/")

    def test_breach_log_list_budget(
        self, auth_client: APIClient, budget_fx: dict[str, Any]
    ) -> None:
        self._assert_budget(auth_client, budget_fx, "pdpa/breach-log/")

    # -- the shared assertion -------------------------------------------

    def _assert_budget(
        self, client: APIClient, fx: dict[str, Any], endpoint: str
    ) -> None:
        org = fx["org"]
        url = f"/api/v1/{org.id}/{endpoint}"
        with CaptureQueriesContext(connection) as ctx:
            response = client.get(url)
        assert response.status_code == 200, (
            f"{endpoint}: expected 200, got {response.status_code}: "
            f"{getattr(response, 'data', '')}"
        )
        count = _selects_total(ctx)
        budget = BUDGETS[endpoint]
        assert count <= budget, (
            f"QUERY BUDGET EXCEEDED — {endpoint}: {count} SELECTs > budget "
            f"{budget} (the P113 ratchet; budgets SHRINK-ONLY — if this is "
            "a legitimate new cost, it needs a remediation-plan note, not "
            "a budget bump; if the count scales with the seeded N, "
            "downgrade this endpoint to a count-independence gate — "
            "the P89 doctrine)"
        )
