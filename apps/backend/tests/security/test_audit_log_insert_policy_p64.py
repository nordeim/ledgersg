"""
The P64 audit-log INSERT policy gate (the standing pin, wired into the
suite the day it is born — the P63 lesson: a gate that gates nothing).

The finding (session 148, proven live BEFORE this gate existed): the
runtime role ledgersg_app — bound by audit.event_log's FORCE RLS — could
INSERT any row directly: any org_id, any action in the CHECK vocabulary,
any entity attribution. A forged row (org_id=11111111-…, action=CREATE,
entity core.app_user) was inserted live as ledgersg_app and landed (id
322, then cleaned). The audit trail is the IRAS-compliance surface; a
fabricatable trail is not an audit trail.

The remediation (v1.2.3, the §18 block): the INSERT policy becomes

    WITH CHECK ((org_id IS NULL AND core.current_org_id() IS NULL)
                OR org_id = core.current_org_id())

— the pre-org LOGIN/LOGOUT shape (P11/M-8) still passes; the org-
attributed writes must match the tenant context; the SECURITY DEFINER
trigger (audit.log_change, owned by the schema-loading SUPERUSER)
bypasses RLS and is unaffected. The coordinated emission fix
(_emit_auth_audit) sets the org context for the default-org LOGIN/LOGOUT
rows (the one legitimate no-context writer).

The residual (registered, not gate-covered): NULL-org rows with no
tenant context remain insertable by the app role — indistinguishable at
the DB layer from the legitimate pre-org LOGIN shape; the full closure
(SECURITY DEFINER-only writers for every emission site) stays on the
deferred register.
"""

import uuid

import pytest
from django.db import connection
from psycopg.errors import InsufficientPrivilege

from apps.core.models import AuditEventLog

pytestmark = pytest.mark.django_db

# The schema (§15) provisions ledgersg_app with the documented dev
# placeholder password — the same contract test_rls_transaction_isolation
# and test_concurrency_contracts_p17 already rely on.
APP_ROLE = "ledgersg_app"
APP_PASSWORD = "CHANGE_ME_IN_PRODUCTION"


def _pg_policies_for_event_log() -> dict[str, str]:
    """{policyname:cmd -> with_check} for audit.event_log."""
    out: dict[str, str] = {}
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT policyname, cmd, with_check FROM pg_policies "
            "WHERE schemaname = 'audit' AND tablename = 'event_log'"
        )
        for name, cmd, wc in cursor.fetchall():
            out[f"{name}:{cmd}"] = wc or ""
    return out


class TestAuditInsertPolicyShape:
    def test_insert_policy_is_scoped_not_true(self):
        """(S1) The INSERT policy must carry the scoped WITH CHECK.

        RED on the base tree: with_check reads `true` — the app role can
        insert any row. GREEN post-fix: the check constrains org_id to
        the tenant context (with the documented NULL-org pre-login
        branch).
        """
        policies = _pg_policies_for_event_log()
        wc = policies.get("rls_insert_event_log:INSERT", "<missing>")
        assert wc != "true", (
            "audit.event_log's INSERT policy is WITH CHECK (TRUE) — the "
            "runtime role can fabricate audit history for ANY org (the "
            "P64 finding, proven live as ledgersg_app). Apply the §18 "
            "block (schema v1.2.3)."
        )
        # pg_policies renders the function WITHOUT the schema prefix
        # (current_org_id(), not core.current_org_id())
        assert "current_org_id()" in wc, (
            f"the INSERT WITH CHECK must be org-scoped; got: {wc!r}"
        )
        assert "org_id IS NULL" in wc, (
            "the check must keep the pre-org LOGIN shape (org_id NULL "
            f"with no tenant context — the P11/M-8 contract); got: {wc!r}"
        )


class TestAuditInsertPolicyBehavior:
    """(S2 + S3) the role-level proof — as ledgersg_app, the real shape.

    Every scenario runs on its own connection as the runtime role, inside
    a transaction that is rolled back (or never committed) — no residue.
    event_log.org_id carries no FK (the live P64 proof inserted a row
    with a nonexistent org uuid), so the scenarios need no committed
    fixture rows — the policy alone is under test.
    """

    def _connect_as_app(self):
        import psycopg
        from django.conf import settings

        db = settings.DATABASES["default"]
        return psycopg.connect(
            host=db["HOST"] or "127.0.0.1",
            port=db["PORT"] or 5432,
            dbname=db["NAME"],
            user=APP_ROLE,
            password=APP_PASSWORD,
        )

    def test_forged_foreign_org_insert_rejected(self):
        """(S2) the forgery is closed: a foreign-org row, no context.

        This exact statement SUCCEEDED on the base tree (proven live,
        session 148 — row id 322 landed, then was cleaned). It must be
        rejected by the scoped policy.
        """
        conn = self._connect_as_app()
        try:
            forged = "11111111-1111-1111-1111-111111111111"
            with pytest.raises(InsufficientPrivilege) as excinfo, conn.transaction():
                conn.execute(
                    "INSERT INTO audit.event_log "
                    "(org_id, action, entity_schema, entity_table, entity_id) "
                    "VALUES (%s, 'CREATE', 'core', 'app_user', %s)",
                    (forged, forged),
                )
            assert "row-level security" in str(excinfo.value).lower(), (
                f"expected the RLS rejection, got: {excinfo.value}"
            )
        finally:
            conn.close()

    def test_null_org_no_context_insert_still_lands(self):
        """(S3a) the pre-org LOGIN shape is preserved.

        org_id NULL with no tenant context is the P11/M-8 pre-org login
        row — the policy's NULL branch exists for exactly this shape.
        The row is inserted inside the connection's own transaction and
        the transaction is rolled back: the WITH CHECK passing at INSERT
        time is the assertion, the rollback guarantees no residue (the
        app role could not DELETE its own row — the delete policy is
        deny-all by design).
        """
        conn = self._connect_as_app()
        try:
            entity = str(uuid.uuid4())
            cur = conn.execute(
                "INSERT INTO audit.event_log "
                "(org_id, action, entity_schema, entity_table, entity_id) "
                "VALUES (NULL, 'LOGIN', 'core', 'app_user', %s) RETURNING id",
                (entity,),
            )
            row_id = cur.fetchone()[0]
            conn.rollback()
            assert row_id is not None, "the NULL-org row must land"
        finally:
            conn.close()

    def test_context_scoped_insert_lands(self):
        """(S3b) the org-scoped emission path still works.

        With app.current_org_id set (the middleware's own set_config
        contract), an org-matching row lands.
        """
        conn = self._connect_as_app()
        try:
            org = str(uuid.uuid4())
            cur = conn.execute(
                "SELECT set_config('app.current_org_id', %s, true)", (org,)
            )
            cur.fetchone()
            cur = conn.execute(
                "INSERT INTO audit.event_log "
                "(org_id, action, entity_schema, entity_table, entity_id) "
                "VALUES (%s, 'LOGIN', 'core', 'app_user', %s) RETURNING id",
                (org, str(uuid.uuid4())),
            )
            row_id = cur.fetchone()[0]
            conn.rollback()
            assert row_id is not None, "the scoped row must land"
        finally:
            conn.close()

    def test_context_mismatch_rejected(self):
        """(S3c) a row whose org does not match the context is rejected."""
        conn = self._connect_as_app()
        try:
            with pytest.raises(InsufficientPrivilege) as excinfo, conn.transaction():
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, true)",
                    (str(uuid.uuid4()),),
                )
                conn.execute(
                    "INSERT INTO audit.event_log "
                    "(org_id, action, entity_schema, entity_table, entity_id) "
                    "VALUES (%s, 'CREATE', 'core', 'app_user', %s)",
                    (str(uuid.uuid4()), str(uuid.uuid4())),
                )
            assert "row-level security" in str(excinfo.value).lower(), (
                f"expected the RLS rejection, got: {excinfo.value}"
            )
        finally:
            conn.close()




class TestAuthEmissionStillLands:
    """(S4) the _emit_auth_audit helper — both shapes, through the API.

    The scoped policy's one coordinated code change: the emission sets
    the org context for default-org LOGIN rows (the middleware's own
    SET LOCAL pattern). A real login through the API client must land
    the row for BOTH the default-org user and the pre-org user.
    """

    def test_login_emits_row_with_default_org(self, api_client, test_user, test_organisation):
        from apps.core.models import UserOrganisation

        membership = UserOrganisation.objects.filter(
            user=test_user, is_default=True
        ).first()
        assert membership is not None, "the fixture must carry a default org"

        response = api_client.post(
            "/api/v1/auth/login/",
            {"email": test_user.email, "password": "testpassword123"},
            format="json",
        )
        assert response.status_code == 200, response.content

        row = (
            AuditEventLog.objects.filter(user_id=test_user.id, action="LOGIN")
            .order_by("-id")
            .first()
        )
        assert row is not None, (
            "the LOGIN audit row must land for a default-org user — the "
            "P64 emission fix sets the tenant context around the insert "
            "(the scoped policy otherwise rejects the no-context row and "
            "the emission's try/except silently swallows it)"
        )
        assert row.org_id == test_organisation.id
        assert row.entity_id == test_user.id

    def test_login_emits_null_org_row_for_pre_org_user(self, api_client):
        from django.contrib.auth.hashers import make_password

        from apps.core.models import AppUser

        user_id = uuid.uuid4()
        user = AppUser.objects.create(
            id=user_id,
            email=f"p64_preorg_{user_id.hex[:8]}@example.com",
            full_name="P64 Pre Org",
            is_active=True,
        )
        user.password = make_password("testpassword123")
        user.save()

        response = api_client.post(
            "/api/v1/auth/login/",
            {"email": user.email, "password": "testpassword123"},
            format="json",
        )
        assert response.status_code == 200, response.content

        row = (
            AuditEventLog.objects.filter(user_id=user.id, action="LOGIN")
            .order_by("-id")
            .first()
        )
        assert row is not None, (
            "the pre-org LOGIN row (org_id NULL, no tenant context) must "
            "still land — the policy's NULL branch exists for this shape"
        )
        assert row.org_id is None
