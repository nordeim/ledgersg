"""P95 — the RLS fail-closed repair on the tenant-root tables (audit A04).

The 2026-12-05 independent audit (finding A04, High, **Verified live at
the DB layer**) showed the NULL-context read-all branch on the three
tenant-root tables: with NO tenant context, ``ledgersg_app`` could read
EVERY organisation (including a plaintext Peppol access-point API key),
every membership and every role:

* ``rls_select_organisation``  — ``core.current_org_id() IS NULL OR …``
* ``rls_select_user_organisation`` — the same shape
* ``rls_select_role`` — the same shape

The fix (T4, schema v1.2.6): the three SELECT policies became
membership/org-context based, and the middleware sets
``app.current_user_id`` EARLY — before the membership verification, and
on EVERY authenticated request (the org-list route reads memberships
with no org context; today it carries NO context at all, which is
exactly what the NULL-branch was serving).

These tests are behavioral, in the §151 precedent's shape
(``TransactionTestCase`` — the psycopg read is a SECOND connection, so
fixture data must be committed; unmanaged models are cleaned up in
tearDown because they sit outside Django's truncation).
"""

import uuid

import psycopg
from django.conf import settings
from django.test import TransactionTestCase
from django.utils import timezone

from apps.core.models import AppUser, Organisation, Role, UserOrganisation


def _make_role(org):
    return Role.objects.create(
        org=org,
        name="Owner",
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


def _connect_app_role():
    db = settings.DATABASES["default"]
    # The schema (§15) provisions ledgersg_app with the placeholder
    # password; tests rely on the documented dev default.
    return psycopg.connect(
        host=db["HOST"],
        port=db["PORT"],
        dbname=db["NAME"],
        user="ledgersg_app",
        password="CHANGE_ME_IN_PRODUCTION",
    )


class TestTenantRootPoliciesFailClosedP95(TransactionTestCase):
    """The A04 contract: no context → no rows; user context → own rows."""

    def setUp(self):
        self.org = Organisation.objects.create(
            name="P95 Org A",
            base_currency="SGD",
            uen=f"T{uuid.uuid4().hex[:10]}",
        )
        self.role = _make_role(self.org)
        self.user = AppUser.objects.create_user(
            email=f"p95_{uuid.uuid4().hex[:8]}@example.com",
            password="testpass123",
        )
        UserOrganisation.objects.create(
            user=self.user, org=self.org, role=self.role,
            accepted_at=timezone.now(),
        )
        self._orgs = [self.org]
        self._users = [self.user]

    def tearDown(self):
        # unmanaged models are outside Django's truncation — clean up
        # manually so later tests do not hit unique leftovers
        UserOrganisation.objects.filter(user__in=self._users).delete()
        for org in self._orgs:
            Organisation.objects.filter(id=org.id).delete()
        AppUser.objects.filter(id__in=[u.id for u in self._users]).delete()

    def test_null_context_reads_zero_organisation_rows(self):
        conn = _connect_app_role()
        try:
            rows = conn.execute(
                "SELECT count(*) FROM core.organisation"
            ).fetchone()
            assert rows[0] == 0, (
                f"With NO tenant context the app role must see ZERO "
                f"organisation rows — got {rows[0]} (audit A04: the "
                f"NULL-context read-all branch)"
            )
        finally:
            conn.close()

    def test_null_context_reads_zero_membership_rows(self):
        conn = _connect_app_role()
        try:
            rows = conn.execute(
                "SELECT count(*) FROM core.user_organisation"
            ).fetchone()
            assert rows[0] == 0, (
                f"With NO tenant context the app role must see ZERO "
                f"membership rows — got {rows[0]} (audit A04)"
            )
        finally:
            conn.close()

    def test_user_context_sees_only_own_membership_rows(self):
        conn = _connect_app_role()
        try:
            with conn.transaction():
                conn.execute(
                    "SELECT set_config('app.current_user_id', %s, true)",
                    [str(self.user.id)],
                )
                rows = conn.execute(
                    "SELECT org_id FROM core.user_organisation"
                ).fetchall()
                org_ids = {r[0] for r in rows}
                assert org_ids == {self.org.id}, (
                    f"The user context must scope the membership read to "
                    f"the caller's own orgs — got {org_ids}"
                )
                # the org row itself is readable through the membership
                org_rows = conn.execute(
                    "SELECT count(*) FROM core.organisation"
                ).fetchone()
                assert org_rows[0] == 1, (
                    f"The user context must see exactly their own "
                    f"organisation — got {org_rows[0]}"
                )
                # system roles stay visible (org_id IS NULL), org roles
                # only through the membership
                role_rows = conn.execute(
                    "SELECT count(*) FROM core.role WHERE org_id IS NULL"
                ).fetchone()
                assert role_rows[0] >= 1, (
                    "system roles (org_id IS NULL) must stay readable"
                )
        finally:
            conn.close()

    def test_foreign_user_context_sees_no_other_org(self):
        other = AppUser.objects.create_user(
            email=f"p95_other_{uuid.uuid4().hex[:8]}@example.com",
            password="pass12345",
        )
        self._users.append(other)
        conn = _connect_app_role()
        try:
            with conn.transaction():
                conn.execute(
                    "SELECT set_config('app.current_user_id', %s, true)",
                    [str(other.id)],
                )
                # a user with NO membership sees no org rows at all
                rows = conn.execute(
                    "SELECT count(*) FROM core.organisation"
                ).fetchone()
                assert rows[0] == 0, (
                    "A user context with no memberships must see ZERO "
                    "organisation rows (the membership is the read grant)"
                )
        finally:
            conn.close()


class TestMiddlewareUserContextOrderingP95:
    """The middleware contract: the user context is set BEFORE the
    membership verification (the ordering the membership-based policies
    require), and the authenticated non-org-scoped path carries the
    user context (the org-list route's read)."""

    def test_user_context_precedes_membership_verification(self):
        from pathlib import Path

        source = Path(
            settings.BASE_DIR / "common" / "middleware" / "tenant_context.py"
        ).read_text()
        # the first AUTHENTICATED user-context SET (the parameterised
        # form that carries the caller's id — not the unauthenticated
        # branch's NULL reset) must precede the membership verification.
        call_start = source.index("def __call__")
        body = source[call_start:]
        user_ctx = body.find('SET LOCAL app.current_user_id = %s')
        membership = body.find("self._verify_org_membership(")
        assert user_ctx != -1 and membership != -1, (
            "the middleware must set the authenticated user context and "
            "verify membership in __call__"
        )
        assert user_ctx < membership, (
            "the authenticated app.current_user_id SET must precede the "
            "membership verification — the membership-based policies "
            "(A04) require the user context at the membership read"
        )
