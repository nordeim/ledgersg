"""
pytest configuration for LedgerSG backend.

Fixtures and utilities for integration testing.
"""

import uuid
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.utils import timezone as dj_tz
from rest_framework.test import APIClient

# Import models
from apps.core.models import (
    Account,
    AppUser,
    FiscalPeriod,
    FiscalYear,
    InvoiceDocument,
    Organisation,
    Role,
    TaxCode,
    UserOrganisation,
)

# P32/BE-P32-M2 (the F821 closure): the string annotations below
# reference Contact, whose import lives inside the function bodies (the
# Django circular-avoidance pattern). TYPE_CHECKING makes the names
# resolvable to static checkers without importing at runtime.
if TYPE_CHECKING:
    from rest_framework_simplejwt.tokens import RefreshToken

    from apps.core.models import Contact


# P294 — the whitenoise noise closure (the warnings ratchet's own
# subject). WhiteNoiseMiddleware re-reads STATIC_ROOT on every test
# Client's middleware load; a missing directory answers one
# ``UserWarning: No directory at: .../staticfiles/`` per client — the
# 196-warning dev-env artifact that drowned the aware-clock and
# third-party families the P266 ratchet exists to watch. The session
# ensures the directory exists before the FIRST Client loads (the same
# contract ``collectstatic`` gives production); the family count then
# measures signal, not checkout state. Pinned by
# tests/core/test_static_root_noise_p294.py.
# P295/H-1: the target is the TESTING profile's own STATIC_ROOT (the
# host tempdir, config/settings/testing.py) — never the checkout — so
# this mkdir also holds on the z-mirror's read-only /repo mount (w3).
@pytest.fixture(scope="session", autouse=True)
def _static_root_present() -> None:
    Path(settings.STATIC_ROOT).mkdir(parents=True, exist_ok=True)


# =============================================================================
# Helpers
# =============================================================================


def unique_uen() -> str:
    """P294/Wave A — a run-unique UEN in the fixture's own value shape.

    The z-mirror's own feedback (docs/z_sandbox_deploy_run_tests_log.md,
    the post-P293 rebuild): the shared fixture's hardcoded UEN
    ``123456789A`` poisoned the reused test volume — 3544
    ``organisation_uen_key`` UniqueViolations after a crashed
    ``transaction=True`` run left the committed row behind. The
    mirror log's prescription: "unique UEN per fixture / test" — the
    same uuid-seeded discipline the suite already applies at 30+
    per-test sites. The shape stays the local-company form
    (9 digits + a check letter — the ``^\\d{9}[A-Z]$`` regex class)
    the fixture always
    carried, so no downstream format assertion can flip; the check
    letter is fixed (``K``) because the ACRA validator checks form,
    not the checksum.
    """
    return f"{uuid.uuid4().int % 10**9:09d}K"


# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def api_client() -> APIClient:
    """Return a fresh APIClient."""
    return APIClient()


@pytest.fixture
def test_user() -> AppUser:
    """Create and return a test user.

    P150/H-01: the standing grandfather posture — the test user becomes
    the (privileged, factor-less) Owner of the test organisation, and
    the enrolment gate would refuse every sensitive seam past the
    window. The suite's filing/export/payment tests exercise their OWN
    doctrines, not the enrolment one; the dedicated suite
    (test_mfa_enrolment_gate_p150.py) owns that doctrine with its own
    fixtures. The 14-day stamp mirrors the production bootstrap.

    P197 (the verified-email gates): the test user is VERIFIED by
    default — the production bootstrap posture (a user this far into
    the suite is a real verified account; the login/refresh/org gates
    are the P197 doctrine, owned by the dedicated suite
    test_verified_email_gates_p197.py with its own unverified rows).
    """
    from datetime import timedelta


    user_id = uuid.uuid4()
    user = AppUser.objects.create(
        id=user_id,
        email=f"test_{user_id.hex[:8]}@example.com",
        full_name="Test User",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
        email_verified_at=dj_tz.now(),
    )
    user.password = make_password("testpassword123")
    user.save()
    return user


@pytest.fixture
def test_organisation(test_user: AppUser) -> Organisation:
    """Create and return a test organisation with the user as Owner."""
    from apps.core.models import DocumentSequence

    org_id = uuid.uuid4()
    org = Organisation.objects.create(
        id=org_id,
        name="Test Organisation",
        legal_name="Test Organisation Pte Ltd",
        # P294/Wave A: the run-unique mint (the mirror's test-isolation
        # prescription) — never a shared literal under --reuse-db
        uen=unique_uen(),
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
        # P310/Wave E2 (the supplier-address arm of the P129 gate): the
        # canonical org fixture carries an address — a full tax invoice
        # above S$1,000 requires the SUPPLIER side too now, and a
        # compliant-by-default fixture keeps every approval-path consumer
        # green without per-test overrides (the P129 customer-address
        # precedent, the org's own side).
        address_line_1="1 Raffles Place",
        city="Singapore",
        country="SG",
    )

    # Create document sequences for journal entries + sales documents
    # (core.get_next_document_number raises for unconfigured types, so
    # fixtures must mirror what a seeded organisation has)
    for doc_type, prefix in [
        ("JOURNAL_ENTRY", "JE-"),
        ("SALES_INVOICE", "INV-"),
        ("SALES_CREDIT_NOTE", "CN-"),
        ("SALES_DEBIT_NOTE", "DN-"),
        ("SALES_QUOTE", "QT-"),
        ("PURCHASE_INVOICE", "PUR-"),
    ]:
        DocumentSequence.objects.create(
            org=org,
            document_type=doc_type,
            prefix=prefix,
            next_number=1,
            padding=5,
        )

    # Create Owner role
    owner_role = Role.objects.create(
        org=org,
        name="Owner",
        description="Full access",
        can_manage_org=True,
        can_manage_users=True,
        can_manage_coa=True,
        can_create_invoices=True,
        can_approve_invoices=True,
        can_void_invoices=True,
        can_create_journals=True,
        can_manage_banking=True,
        can_file_gst=True,
        can_view_reports=True,
        can_export_data=True,
        is_system=True,
    )

    # Assign user as Owner

    UserOrganisation.objects.create(
        user=test_user,
        org=org,
        role=owner_role,
        is_default=True,
        invited_at=dj_tz.now(),
        accepted_at=dj_tz.now(),
    )

    return org


@pytest.fixture
def auth_client(api_client: APIClient, test_user: AppUser) -> APIClient:
    """Return an authenticated APIClient — minted through the REAL
    login seam (``generate_tokens``) so the session carries the P149
    sid claim (the step-up window is lineage-bound: a fixture token
    without the sid would fail every step-up gate closed)."""
    from apps.core.services.auth_service import generate_tokens

    tokens = generate_tokens(test_user)
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
    )
    return api_client


@pytest.fixture
def test_tax_codes(test_organisation: Organisation) -> dict[str, TaxCode]:
    """Create standard tax codes for the organisation."""
    codes = {}

    # Tax code data matching SQL schema fields
    # NOTE: SQL schema has NOT NULL constraint on rate, so use 0.0000 instead of None
    # NOTE: SQL chk_io_flag requires is_input=TRUE OR is_output=TRUE OR code='NA'
    tax_code_data = [
        (
            "SR",
            "Standard-Rated",
            "Standard-Rated Supply",
            Decimal("0.09"),
            True,
            False,
            True,
            1,
            None,
            6,
        ),
        ("ZR", "Zero-Rated", "Zero-Rated Supply", Decimal("0.00"), True, False, True, 2, None, 6),
        ("ES", "Exempt", "Exempt Supply", Decimal("0.00"), False, True, True, 3, None, None),
        (
            "OS",
            "Out-of-Scope",
            "Out of Scope Supply",
            Decimal("0.00"),
            False,
            True,
            False,
            None,
            None,
            None,
        ),
        (
            "TX",
            "Taxable Purchase",
            "Taxable Purchase",
            Decimal("0.09"),
            False,
            True,
            True,
            None,
            5,
            7,
        ),
    ]

    for (
        code,
        name,
        description,
        rate,
        is_gst_charged,
        is_input,
        is_output,
        f5_supply_box,
        f5_purchase_box,
        f5_tax_box,
    ) in tax_code_data:
        tc = TaxCode.objects.create(
            org=test_organisation,
            code=code,
            name=name,
            description=description,
            rate=rate,
            is_gst_charged=is_gst_charged,
            is_input=is_input,
            is_output=is_output,
            is_claimable=True,
            f5_supply_box=f5_supply_box,
            f5_purchase_box=f5_purchase_box,
            f5_tax_box=f5_tax_box,
            is_active=True,
            effective_from=date(2024, 1, 1),
        )
        codes[code] = tc

    return codes


@pytest.fixture
def test_accounts(test_organisation: Organisation) -> dict[str, Account]:
    """Create standard accounts for the organisation."""
    accounts = {}

    # Mirrors the real seed chart (core.seed_default_chart_of_accounts):
    # 2200 is Accrued Expenses and GST Output lives at 2600 (P5/H-4 — the
    # old fixture mislabelled 2200 as GST Output Tax, the same wrong map
    # the journal resolvers encoded). P47/BE-P47-M2 alignment: 2510
    # Deposits Received + 1410 Deposits Paid join the chart — the seed
    # creates them for every real org, and an unallocated payment's
    # remainder posts there.
    # P208 (audit 2's R9-M1's account-class half): the flags now MIRROR
    # the real seed (core.seed_default_chart_of_accounts) — pre-P208
    # this fixture stamped is_system=True on EVERY account (a fixture
    # simplification that diverged from the seed and would have made
    # the control-account guard fire on every revenue line in the
    # corpus). The seed's own truth: the AR/AP pair is
    # system+control (1200/2100), the GST input/output family is
    # system (1600/2600), and every operating account (revenue,
    # expenses, deposits, FX, rounding) is NEITHER — the manual journal
    # surface's ordinary class.
    account_data = [
        ("1200", "Accounts Receivable", "ASSET_CURRENT", True, True),
        ("1410", "Deposits Paid", "ASSET_CURRENT", False, False),
        ("1600", "GST Input Tax", "ASSET_CURRENT", True, False),
        ("2100", "Accounts Payable", "LIABILITY_CURRENT", True, True),
        ("2200", "Accrued Expenses", "LIABILITY_CURRENT", False, False),
        ("2510", "Deposits Received", "LIABILITY_CURRENT", False, False),
        ("2600", "GST Output Tax", "LIABILITY_CURRENT", True, False),
        ("4000", "Sales Revenue", "REVENUE", False, False),
        ("5000", "Cost of Sales", "COS", False, False),
        ("6100", "Rent Expense", "EXPENSE_ADMIN", False, False),
        # P82: the FX recognition accounts — the real seed chart carries
        # these (7500 Foreign Exchange Gain / 8100 Foreign Exchange
        # Loss, verified live); the fixture mirror was missing them and
        # the P82 realized-FX posting resolves them by code.
        ("7500", "Foreign Exchange Gain", "OTHER_INCOME", False, False),
        ("8100", "Foreign Exchange Loss", "OTHER_EXPENSE", False, False),
        # P96/A17: the rounding control account — the real seed chart
        # carries 6990 Rounding Difference (verified live); the FX
        # conversion residue posts there as an explicit line.
        ("6990", "Rounding Difference", "OTHER_EXPENSE", False, False),
    ]

    for code, name, account_type, is_system, is_control in account_data:
        acc = Account.objects.create(
            org=test_organisation,
            code=code,
            name=name,
            account_type=account_type,
            is_system=is_system,
            is_control=is_control,
            is_active=True,
        )
        accounts[code] = acc

    return accounts


@pytest.fixture
def test_fiscal_period(test_organisation: Organisation) -> FiscalPeriod:
    """Create a fiscal year with periods for the organisation."""
    fy = FiscalYear.objects.create(
        org=test_organisation,
        label="FY2024",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        is_closed=False,
    )

    # Create January period
    period = FiscalPeriod.objects.create(
        org=test_organisation,
        fiscal_year=fy,
        label="January 2024",
        period_number=1,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31),
        is_open=True,
    )

    return period


@pytest.fixture
def test_invoice(test_organisation: Organisation) -> InvoiceDocument:
    """Create and return a test invoice."""
    contact = create_test_contact(test_organisation)
    return create_test_invoice(test_organisation, contact)


# =============================================================================
# Helper Functions
# =============================================================================


def mint_refresh(user: AppUser) -> "RefreshToken":
    """Mint a session-claims RefreshToken for a user (the P310/Wave A
    test-mint doctrine: tv/sid are REQUIRED claims on every authenticated
    surface, so every test mint rides the platform's own stamping shape —
    auth_service.generate_tokens stamps exactly these two claims; the
    deliberate claimless/wrong-claim mints stay in the machinery tests
    [test_token_version_epoch_p243, test_logout_sid_scoping_p251,
    test_required_claims_p310] where the guard itself is the subject)."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    refresh["sid"] = uuid.uuid4().hex
    refresh["tv"] = (
        AppUser.objects.filter(pk=user.pk)
        .values_list("token_version", flat=True)
        .first()
        or 0
    )
    # the org claims, exactly as the platform mint stamps them (the
    # RLS context middleware derives the org from default_org_id —
    # a test mint without them is not the platform's shape)
    user_org = (
        UserOrganisation.objects.filter(
            user=user, is_default=True, org__is_active=True
        )
        .order_by("-accepted_at", "-created_at")
        .first()
    )
    if user_org:
        refresh["default_org_id"] = str(user_org.org_id)
        refresh["default_org_name"] = user_org.org.name
    return refresh


def get_auth_token(user: AppUser) -> str:
    """Generate JWT access token for a user (the session-claims shape:
    sid + tv stamped, exactly like the platform mint — P310/Wave A)."""
    refresh = mint_refresh(user)
    return str(refresh.access_token)


def create_test_contact(org: Organisation, **kwargs: Any) -> "Contact":
    """Create a test contact for an organisation."""
    from apps.core.models import Contact

    defaults = {
        "contact_type": "CUSTOMER",  # Required field per SQL CHECK constraint
        "name": "Test Contact",
        "company_name": "Test Company",
        "email": "contact@example.com",
        # P129 (audit 1's F-03): the canonical test contact carries an
        # address — the full tax-invoice gate requires it above S$1,000,
        # and a compliant-by-default fixture keeps every approval-path
        # consumer green without per-test overrides.
        "address_line_1": "1 Test Street",
        "city": "Singapore",
        "country": "SG",
        "is_customer": True,
        "is_supplier": False,
        "payment_terms_days": 30,
        "is_active": True,
    }
    defaults.update(kwargs)

    return Contact.objects.create(org=org, **defaults)


def create_test_invoice(
    org: Organisation, contact: "Contact", **kwargs: Any
) -> "InvoiceDocument":
    """Create a test invoice for testing.

    P100/A18: the number honours the new allocation contract when the
    caller does not pin one — a DRAFT/SENT row carries a non-legal
    DRAFT-<hex12> reference (unique per call), an APPROVED/settled row
    carries the legal-shaped INV-00001 (the callers that create several
    issued invoices in one org keep passing their own document_number,
    as before). An explicit document_number kwarg is always honoured.
    """
    from apps.core.models import InvoiceDocument

    defaults = {
        "document_type": "SALES_INVOICE",
        "contact": contact,
        "issue_date": dj_tz.localdate(),
        "due_date": dj_tz.localdate() + timedelta(days=30),
        "status": "DRAFT",
        "notes": "Test notes",
    }
    defaults.update(kwargs)

    if "document_number" not in defaults:
        if defaults.get("status", "DRAFT") in ("DRAFT", "SENT"):
            defaults["document_number"] = f"DRAFT-{uuid.uuid4().hex[:12]}"
        else:
            defaults["document_number"] = "INV-00001"

    return InvoiceDocument.objects.create(org=org, **defaults)


def issue_test_document(document: "InvoiceDocument") -> "InvoiceDocument":
    """P100/A18: the direct-ORM approval honouring the allocation contract.

    The ORM fixtures that bypass ``approve_document`` flip status and post
    directly; a document still carrying its DRAFT- reference must get the
    legal-shaped number AT the flip (the service path allocates its own).
    A legal-looking number is left untouched (the caller pinned one)."""
    if document.document_number.startswith("DRAFT-"):
        document.document_number = f"INV-{uuid.uuid4().int % 10**5:05d}"
    document.status = "APPROVED"
    document.save()
    return document


# =============================================================================
# pytest Configuration
# =============================================================================


def pytest_configure(config: pytest.Config) -> None:
    """Configure pytest environment."""
    import django

    django.setup()


@pytest.fixture(scope="session")
def django_db_setup() -> None:
    """Use existing test database."""
    pass


# Markers
# P171's live lesson (re-validated this sprint): the rebind block below is
# LIVE runtime code — tests/security/test_auth_org_context.py:19 relies on
# pytest.mark.integration resolving to django_db(transaction=True). The
# MarkGenerator attr-defined family is the stub-vs-runtime registry gap:
# mypy cannot see the ini marker registry, so each rebinding line carries
# its own declarative ignore (never delete the block).
pytest.mark.integration = pytest.mark.django_db(transaction=True)  # type: ignore[attr-defined]
pytest.mark.unit = pytest.mark.django_db(transaction=False)  # type: ignore[attr-defined]
pytest.mark.security = pytest.mark.django_db(transaction=True)  # type: ignore[attr-defined]
pytest.mark.workflow = pytest.mark.django_db(transaction=True)  # type: ignore[attr-defined]
