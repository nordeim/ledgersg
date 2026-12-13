"""
P144 — the READ-ONLY-TRANSACTION DOCTRINE for safe-method requests
(audit 1's F-05 deeper half — the register's head; the PDF route's
named closure).

The 2026-12-08 independent audit (finding F-05, Medium): "One DB
transaction spans the entire org-scoped request … Slow external
calls hold locks and connections … This is also a lock-duration
risk for select_for_update paths … Fix: Keep the middleware, but
move non-DB I/O … or render PDFs in a read-only view using SET
with a short-lived transaction."

P134 closed the executable half (the role-level statement_timeout
30s + idle_in_transaction_session_timeout 60s rung + the PDF-route
time-budget tripwire). P144 closes the deeper half — the read-only
transaction doctrine: every safe-method HTTP request (GET / HEAD /
OPTIONS) runs inside a SET TRANSACTION READ ONLY transaction at
the middleware's C-03 request-spanning seam. A GET can never
write, never take a row lock; write methods (POST / PUT / PATCH /
DELETE) keep the read-write shape unchanged.

The live PG-17 probes this sprint pinned the mechanics the tests
ride:
- SET TRANSACTION READ ONLY after BEGIN, before the first query,
  is honored: a write is refused with SQLSTATE 25006 ("cannot
  execute CREATE TABLE in a read-only transaction").
- SET LOCAL still lands inside a read-only transaction (the RLS
  GUC pair keeps working).
- Inside a SAVEPOINT (the pytest shape — the middleware's atomic
  nests as a savepoint inside the TestCase transaction) the
  read-only attribute scopes to the subtransaction only, so the
  doctrine reproduces faithfully under test while the outer test
  transaction stays read-write.

The write-shape census (the doctrine's blast radius, validated at
HEAD): no GET view in the tree writes — the audit-log CSV export
is a read by its own doctrine (audit_log.py:142), the banking
suggest-matches GET, the reporting/coa reads, and the PDPA GET
trio are all reads; the auth namespace is not org-scoped and never
opens a middleware transaction. The full suite is the systematic
backstop.
"""

from pathlib import Path

import pytest
from django.contrib.auth import get_user_model
from django.db import connection
from django.http import HttpResponse
from django.test import RequestFactory
from django.utils import timezone

from apps.core.models import Organisation, Role, UserOrganisation
from common.middleware.tenant_context import TenantContextMiddleware

User = get_user_model()

MIDDLEWARE_SOURCE = Path(
    "common/middleware/tenant_context.py"
)


@pytest.fixture
def test_org():
    org = Organisation.objects.create(
        name="P144 Read-Only Doctrine Org", base_currency="SGD", gst_registered=False
    )
    return org


@pytest.fixture
def test_role(test_org):
    return Role.objects.create(
        org=test_org,
        name="OWNER",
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
    )


@pytest.fixture
def test_user_with_org(test_org, test_role):
    user = User.objects.create_user(
        email="p144_doctrine@example.com", password="testpass123"
    )
    UserOrganisation.objects.create(
        user=user, org=test_org, role=test_role, accepted_at=timezone.now()
    )
    return user


def _read_only_probe_view(captured: dict) -> HttpResponse:
    """A view that records the transaction's read-only state from
    INSIDE the middleware's own transaction (the same connection,
    the same open transaction — the doctrine's ground truth)."""

    def view(request):
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_setting('transaction_read_only')")
            captured["transaction_read_only"] = cursor.fetchone()[0]
        return HttpResponse("ok")

    return view


@pytest.mark.django_db
class TestReadOnlyTransactionDoctrineP144:
    """P144 — the safe-method read-only-transaction doctrine."""

    # -- 1. the doctrine proper ------------------------------------------------

    def test_get_request_transaction_is_read_only(self, test_org, test_user_with_org):
        """RED for P144: an authenticated GET to an org-scoped path must
        run inside a read-only transaction — the C-03 request-spanning
        transaction is marked READ ONLY for safe methods."""
        captured: dict = {}
        factory = RequestFactory()
        request = factory.get(f"/api/v1/{test_org.id}/banking/bank-accounts/")
        request.user = test_user_with_org

        mw = TenantContextMiddleware(_read_only_probe_view(captured))
        response = mw(request)

        assert response.status_code == 200
        assert captured["transaction_read_only"] == "on", (
            "the GET request-spanning transaction must be READ ONLY "
            f"(got {captured.get('transaction_read_only')!r})"
        )

    def test_post_request_transaction_is_read_write(self, test_org, test_user_with_org):
        """The write path is UNTOUCHED by the doctrine: a POST opens the
        request-spanning transaction read-write exactly as before."""
        captured: dict = {}
        factory = RequestFactory()
        request = factory.post(f"/api/v1/{test_org.id}/banking/bank-accounts/")
        request.user = test_user_with_org

        mw = TenantContextMiddleware(_read_only_probe_view(captured))
        response = mw(request)

        assert response.status_code == 200
        assert captured["transaction_read_only"] == "off", (
            "the POST request-spanning transaction must stay READ-WRITE "
            f"(got {captured.get('transaction_read_only')!r})"
        )

    def test_get_request_write_is_refused_at_the_db(self, test_org, test_user_with_org):
        """The doctrine's teeth: a write attempted inside a GET request's
        transaction is refused AT THE DATABASE with the typed 25006
        read_only_sql_transaction refusal — the live probe's exact
        class, reproduced through the middleware."""

        def writing_view(request):
            with connection.cursor() as cursor:
                cursor.execute("CREATE TEMP TABLE p144_probe (x int)")
            return HttpResponse("should-not-reach")

        factory = RequestFactory()
        request = factory.get(f"/api/v1/{test_org.id}/banking/bank-accounts/")
        request.user = test_user_with_org

        mw = TenantContextMiddleware(writing_view)
        with pytest.raises(Exception) as excinfo:
            mw(request)

        message = str(excinfo.value).lower()
        assert "read-only" in message and "transaction" in message, (
            f"a GET-shaped write must be refused by the DB with the typed "
            f"read-only refusal; got: {excinfo.value!r}"
        )

    def test_post_request_write_completes(self, test_org, test_user_with_org):
        """The write path is provably intact: an ORM write attempted
        inside a POST request's transaction succeeds (and is rolled
        back by the test framework's own transaction)."""

        def writing_view(request):
            Organisation.objects.create(
                name="P144 POST write probe",
                uen="P144PROBEUEN1",
                base_currency="SGD",
                gst_registered=False,
            )
            return HttpResponse("written")

        factory = RequestFactory()
        request = factory.post(f"/api/v1/{test_org.id}/banking/bank-accounts/")
        request.user = test_user_with_org

        mw = TenantContextMiddleware(writing_view)
        response = mw(request)

        assert response.status_code == 200
        assert Organisation.objects.filter(name="P144 POST write probe").exists()

    # -- 2. the auxiliary branches ---------------------------------------------

    def test_unauthenticated_org_scoped_get_is_read_only(self, test_org):
        """The NULL-RLS branch: an unauthenticated GET to an org-scoped
        path (the middleware sets RLS to NULL and runs the view inside
        the transaction) is also read-only — the doctrine is uniform
        across every transaction the middleware opens."""
        captured: dict = {}
        factory = RequestFactory()

        class AnonymousUser:
            is_authenticated = False

        request = factory.get(f"/api/v1/{test_org.id}/banking/bank-accounts/")
        request.user = AnonymousUser()

        mw = TenantContextMiddleware(_read_only_probe_view(captured))
        mw(request)

        assert captured["transaction_read_only"] == "on", (
            "the unauthenticated org-scoped GET transaction must be READ ONLY "
            f"(got {captured.get('transaction_read_only')!r})"
        )

    def test_authenticated_non_org_scoped_get_is_read_only(self, test_user_with_org):
        """The orgs-list branch: an authenticated GET to a non-org-scoped
        path (the middleware opens the user-context-only transaction)
        is also read-only — POST /api/v1/organisations/ keeps
        read-write, GET /api/v1/organisations/ is a read."""
        captured: dict = {}
        factory = RequestFactory()
        request = factory.get("/api/v1/organisations/")
        request.user = test_user_with_org

        mw = TenantContextMiddleware(_read_only_probe_view(captured))
        response = mw(request)

        assert response.status_code == 200
        assert captured["transaction_read_only"] == "on", (
            "the authenticated non-org-scoped GET transaction must be "
            f"READ ONLY (got {captured.get('transaction_read_only')!r})"
        )

    # -- 3. the static source gate (the byte-pin pattern) ----------------------

    def test_the_doctrine_covers_every_transaction_site(self) -> None:
        """The static gate: the middleware source must carry the
        read-only helper call at ALL FOUR transaction sites (the
        unauthenticated org-scoped branch, the authenticated
        non-org-scoped branch, the no-org-id branch, and the main
        org-scoped branch) — a fifth site appearing without the
        branch, or one of the four dropping it, goes RED."""
        backend_root = Path(__file__).resolve().parents[2]
        source = (backend_root / MIDDLEWARE_SOURCE).read_text()

        assert "_mark_read_only_if_safe" in source, (
            "the middleware must carry the P144 read-only helper"
        )
        call_sites = source.count("self._mark_read_only_if_safe(cursor, request)")
        assert call_sites == 4, (
            f"the middleware's four transaction sites must each call "
            f"the read-only marker; found {call_sites} call sites "
            f"(expected 4)"
        )
        assert "SET TRANSACTION READ ONLY" in source, (
            "the doctrine's SQL must be the first-statement marking"
        )
